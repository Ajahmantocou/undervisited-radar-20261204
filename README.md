# Undervisited Radar — Rank the Next Roblox Breakout

[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/Ajahmantocou/undervisited-radar-20261204/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/Ajahmantocou/undervisited-radar-20261204/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

Program offline (Python 3.13, stdlib murni) yang membaca satu snapshot
game Roblox dari `/input/<id>.in` dan menulis peringkat maksimal 10 game
di bawah 25.000 kunjungan yang diprediksi menembus 100.000 kunjungan
dalam 30 hari ke `/output/<id>.out`, sebagai `{"ranked": [...]}`.

## Cara kerja

Untuk tiap game eligible, program menghitung 27 fitur dari 14 hitungan
kunjungan hariannya — tren robust (slope Theil–Sen atas log kunjungan
harian), level robust (median 3/5/7 hari terakhir, kebal terhadap spike
satu hari), rasio favorites, durasi sesi rata-rata, usia game, jarak ke
target 100k, proyeksi 30 hari dengan pertumbuhan yang meluruh, plus
istilah khusus untuk game baru (≤4 hari riwayat). Sebuah model logistik
yang difit pada 12 snapshot latihan publik dari kit menilai tiap game;
yang skornya ≥ 0,25 masuk daftar, terkuat dulu, maksimal 10.

Detektor minggu tenang: bila seluruh platform sedang melambat (median
tren game established ≤ −0,0175 dan hampir tak ada game yang trennya
naik), program menjawab daftar kosong — pada minggu seperti itu memang
tidak ada yang breakout, dan satu pick saja sudah bernilai 0.

## Hasil latihan (checker resmi kit, bar 0,4)

12 dari 13 contoh lolos, termasuk contoh `ex1` (skor 1,0) dan ketiga
minggu tanpa breakout (skor 1,0 lewat jawaban kosong). Satu-satunya
yang gagal adalah p01 (minggu quiet dengan breakout launch yang
kunjungannya menurun di snapshot — tidak ada sinyal yang bisa
menangkapnya). Rata-rata DCG 12 latihan: 0,72 (validasi
leave-one-case-out: 0,71, lolos 11/12). Waktu run ~0,1 detik per
snapshot; output deterministik (dua run byte-identik).

## Menjalankan

    python3 main.py                # memakai /input/<id>.in → /output/<id>.out
    python3 main.py in.json out.json   # path eksplisit (untuk pengujian lokal)

Dibangun dari nol untuk bounty
[Undervisited Radar](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
di make.fun. Lisensi MIT.

Catatan: program hanya memakai pustaka standar Python, tanpa jaringan
dan tanpa angka acak — dua run pada snapshot yang sama selalu
menghasilkan byte yang identik.
