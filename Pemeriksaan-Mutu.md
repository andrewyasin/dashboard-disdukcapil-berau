# Pemeriksaan mutu ulasan

Setiap kali `python scripts/scrape.py` selesai menulis ke folder kerja, pemeriksaan otomatis berjalan sebelum langkah commit. Jalankan `python scripts/quality.py` dari folder utama untuk memeriksa ulang secara luring dengan Python 3.12.

1. Buka [riwayat proses](https://github.com/andrewyasin/dashboard-disdukcapil-berau/actions/workflows/update.yml). Periksa status pengambilan, ringkasan mutu, lalu penerbitan bila ada perubahan. Catat waktu dan tautan proses. Waktu pemeriksaan berbeda dari tanggal ulasan dan waktu terbit.
2. Periksa ID, teks, tanggal, bintang, sentimen, status balasan, relasi topik dan kesesuaian agregat. Ringkasan menampilkan jumlah ID unik, relasi topik dan ulasan negatif tanpa balasan. Topik dapat tumpang tindih.
3. Jika audit gagal, proses berhenti sebelum commit otomatis. Pertahankan versi terakhir yang lolos. Untuk pekerjaan lokal gunakan salinan kerja terpisah karena CSV ditulis sebelum audit. Periksa sumber dan skema, koreksi penyebab, jalankan ulang dan cocokkan kembali hasil di dashboard.
4. Setiap bulan, periksa contoh ulasan dan label secara manual. Catat perbedaan, keputusan perbaikan dan hasil uji ulang. Hindari menyalin identitas atau isi ulasan ke laporan publik.
