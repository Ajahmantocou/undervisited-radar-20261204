# Metode

Undervisited Radar mengurutkan gim yang masih sepi kunjungan (di bawah 25 ribu kunjungan) berdasarkan peluangnya menembus 100 ribu kunjungan dalam 30 hari ke depan. Gim yang sudah ramai tidak ikut dinilai: yang dicari adalah sinyal awal sebelum sebuah gim meledak.

## Sinyal tren

- Fitur diturunkan hanya dari 14 hitungan kunjungan harian terakhir tiap gim, sehingga perhitungannya murni offline tanpa data eksternal.
- Sinyal utama meliputi tren kunjungan harian yang robust, akselerasi pertumbuhan, dan rasio kunjungan minggu terakhir dibanding minggu sebelumnya.
- Sinyal pendukung mencakup level kunjungan saat ini, usia gim, favorit, dan pemain aktif (CCU).
- Skor akhir menggabungkan sinyal-sinyal itu menjadi satu peringkat: gim dengan pertumbuhan konsisten dari basis kecil berada di atas gim yang datar atau hanya melonjak sesaat.

## Batas peramalan offline

- Model hanya melihat riwayat kunjungan; ia tidak tahu tentang pembaruan gim, promosi, liputan kreator, atau perubahan platform yang belum tercermin di data.
- Empat belas hari adalah jendela pendek: pola musiman mingguan dan hari libur bisa terlihat seperti tren padahal hanya fluktuasi.
- Peringkat adalah urutan peluang relatif, bukan jaminan bahwa gim teratas pasti menembus ambang kunjungan.

## Positif palsu

Positif palsu terjadi saat gim berperingkat tinggi tetapi pertumbuhannya berhenti. Penyebab umumnya: lonjakan satu hari karena acara atau tautan viral yang tidak berlanjut, basis kunjungan yang sangat kecil sehingga kenaikan absolut kecil terlihat besar secara persentase, dan minggu awal yang terlalu sepi sehingga rasio pertumbuhan tampak luar biasa. Karena itu, hasil peringkat sebaiknya dibaca bersama kurva kunjungan hariannya, bukan sebagai vonis tunggal.
