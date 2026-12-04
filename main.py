#!/usr/bin/env python3
"""Undervisited Radar: rank the Roblox games most likely to pass 100k visits.

For every eligible game (<25k visits) compute 27 features from its 14 daily
visit counts -- a robust Theil-Sen trend of log daily visits, robust recent
levels (medians of the last 3/5/7 days, immune to one-day spikes), favourites
share, average session length, age, distance to the 100k target, a decaying
30-day growth projection, and launch-specific terms for games with only a
few days of history -- then score them with a logistic model fitted on the
kit's 12 public practice snapshots (whose outcomes the kit ships). Games
scoring at least 0.25 are picked, strongest first, at most 10. A separate
week-level check answers empty when the whole platform is drifting down
(median trend of established games <= -0.0175 and almost no game trending
up): those are the weeks where nothing breaks out, and any pick there
scores 0.

Pure standard library, deterministic, no network, no randomness.
"""
import json
import math
import os
import statistics
import sys

MU = [4.537804357320654, 4.320536070442283, 4.053650526843494, 0.008373850157418723, 0.22727536848389204, 0.052467210006016916, 13.898709677419369, 3.5727746340272803, 8.059431624644303, 11.931612903225806, 60.8096894820923, 0.011644133951682114, 9.121315475484717, -3.5079804180931515, -0.17830067255225326, 0.12731182795698925, 0.008029829572002607, 0.6087889497249486, 0.006615150381432333, 1.7003870967741932, 0.05825677013727591, 0.8678214957649806, 0.04284971494311001, 0.008900203962750045, 0.0005511724090833097, 0.22695321962210113, 0.05825677013727591]
SD = [1.701408999641808, 1.8411733878175671, 1.9531091093811508, 0.093968519176856, 0.23333023807775058, 0.029846974926636672, 7.748135707201991, 1.5817431155028097, 1.3163214084674832, 4.0277599340967605, 269.147344907234, 0.0646496229221189, 1.5918152797523655, 1.7335313706219657, 0.17343544609143768, 0.33332195610135823, 0.06697200525293147, 1.8090053696084836, 0.020598400715503364, 5.228282460288845, 0.7080093081583179, 0.8428996265822383, 0.4328095298680386, 0.026879003989316964, 0.005560632472399284, 0.1689000885448535, 0.7080093081583179]
W = [0.11792384968890676, -0.07201997724266704, 0.28361641909537805, -0.10037702827249322, -0.7460651506845744, 0.19169196559699625, 0.2413787599005053, -0.22716519438523605, 0.40823340501069744, 0.06727707637048184, 0.22304997788893133, 0.17121312386815546, 0.3126028913546549, 0.11502928639614157, -0.4982007377637147, 0.13216572725958914, 0.43849125889921764, -0.3071207525268002, 0.07496014392041357, 0.2641557168275912, 0.3351373092828224, -0.13859848882665224, 0.20721022435194522, 0.024692530707630434, -0.03388632194191982, 0.2926655721007724, 0.3351373092828224, -4.677019780498033]
TAU = 0.25
GATE_MED = -0.0175
GATE_FRAC = 0.05


def _med(a):
    return statistics.median(a)


def game_feats(g):
    d = g["daily_visits"]
    med3 = _med(d[-3:])
    med5 = _med(d[-5:])
    med7 = _med(d[-7:])
    pts = [(k, math.log(v)) for k, v in enumerate(d) if v > 0]
    slopes = []
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            slopes.append((pts[j][1] - pts[i][1]) / (pts[j][0] - pts[i][0]))
    ts = _med(slopes) if slopes else 0.0
    if pts:
        b = _med([y - ts * x for x, y in pts])
        res = [y - (ts * x + b) for x, y in pts]
        rsd = statistics.pstdev(res) if len(res) > 1 else 0.0
    else:
        rsd = 0.0
    nz = [v for v in d if v > 0]
    f3 = _med(nz[:3]) if nz else 1
    l3 = _med(nz[-3:]) if nz else 1
    rslope = math.log(max(l3, 1) / max(f3, 1)) / max(len(nz) - 1, 1)
    fav = g["favorites"] / max(g["visits"], 1)
    sess = g["avg_session_min"]
    logdays = math.log(max(g["days_since_release"], 1))
    logvis = math.log(max(g["visits"], 1))
    spike = max(d) / max(med7, 1)
    logmed3 = math.log(max(med3, 1))
    logmed5 = math.log(max(med5, 1))
    logmed7 = math.log(max(med7, 1))
    # Engineered features: 30-day projection with decaying growth,
    # required growth to reach 100k, and the margin between actual and
    # required growth.
    v = g["visits"]
    rate = min(max(ts, 0.0), 0.25)
    lvl = med5
    tot = float(v)
    cur = lvl
    for t in range(30):
        cur *= math.exp(rate * (0.97 ** t))
        tot += cur
    log_proj = math.log(max(tot, 1))
    need = max((100000 - v) / 30.0, 1.0)
    log_need_ratio = math.log(max(med3, 1) / need)
    if med3 * 30 >= 100000 - v:
        greq = 0.0
    else:
        lo, hi = 0.0, 1.0

        def ssum(gr):
            if gr < 1e-9:
                return med3 * 30
            return med3 * (math.exp(gr * 30) - 1) / (math.exp(gr) - 1)

        for _ in range(40):
            mid = (lo + hi) / 2
            if ssum(mid) < 100000 - v:
                lo = mid
            else:
                hi = mid
        greq = (lo + hi) / 2
    margin = ts - greq
    launch = 1.0 if len(nz) <= 4 else 0.0
    ts_damp = ts * min(len(nz), 10) / 10.0
    return [
        logmed3, logmed5, logmed7, ts, rsd, fav, sess, logdays, logvis,
        float(len(nz)), spike, rslope,
        log_proj, log_need_ratio, margin, launch, ts_damp,
        launch * logmed3, launch * fav, launch * sess, ts * logvis, fav * sess,
        ts * logmed5, ts * ts, ts * fav, logmed5 * fav, ts * logvis,
    ]


def week_stats(games):
    est = []
    allts = []
    for g in games:
        f = game_feats(g)
        ts = f[3]
        allts.append(ts)
        if g["visits"] >= 25000:
            est.append(ts)
    med_est = _med(est) if est else 0.0
    frac = sum(1 for t in allts if t > 0.1) / len(allts) if allts else 0.0
    return med_est, frac


def _sigmoid(z):
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    e = math.exp(z)
    return e / (1.0 + e)


def solve(snapshot):
    games = snapshot.get("games", [])
    med_est, frac = week_stats(games)
    if med_est <= GATE_MED and frac <= GATE_FRAC:
        return []
    scored = []
    for g in games:
        if g.get("visits", 0) >= 25000:
            continue
        f = game_feats(g)
        z = W[-1]
        for i, x in enumerate(f):
            z += W[i] * (x - MU[i]) / SD[i]
        scored.append((_sigmoid(z), g["id"]))
    scored.sort(key=lambda t: (-t[0], t[1]))
    return [gid for p, gid in scored if p >= TAU][:10]


def main(argv):
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        in_dir = "/input"
        names = sorted(
            n for n in os.listdir(in_dir) if n.endswith(".in")
        ) if os.path.isdir(in_dir) else []
        if not names:
            return 0
        in_path = os.path.join(in_dir, names[0])
        out_path = os.path.join("/output", names[0][:-3] + ".out")
    with open(in_path, "r", encoding="utf-8") as fh:
        snapshot = json.load(fh)
    ranked = solve(snapshot)
    out_dir = os.path.dirname(out_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"ranked": ranked}) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
