# Dashboard Ulasan Disdukcapil Kabupaten Berau

Lihat pengalaman pengguna [aplikasi Disdukcapil Berau di Google Play](https://play.google.com/store/apps/details?id=com.disdukcapil.berau) melalui distribusi bintang, tren ulasan, topik pembahasan, dan balasan pengembang.

**[Buka dashboard web](https://andrewyasin.github.io/dashboard-disdukcapil-berau/)** · [Lihat data](docs/) · [Cek riwayat pembaruan](https://github.com/andrewyasin/dashboard-disdukcapil-berau/actions/workflows/update.yml)

| Saya ingin… | Mulai di sini |
| --- | --- |
| Membaca ulasan tanpa memasang aplikasi | [Panduan pembaca](#panduan-pembaca) |
| Mencoba dashboard di komputer | [Pratinjau lokal](#pratinjau-lokal) |
| Mengambil ulasan terbaru | [Pembaruan data](#pembaruan-data) |
| Menggunakan proyek untuk aplikasi lain | [Adaptasi untuk aplikasi lain](#adaptasi-untuk-aplikasi-lain) |
| Membuat laporan sendiri | [Google Sheets dan Looker Studio](#google-sheets-dan-looker-studio) |

## Panduan pembaca

Misalnya, Anda ingin mengetahui kendala saat pengguna masuk ke akun.

1. Buka [dashboard web](https://andrewyasin.github.io/dashboard-disdukcapil-berau/) dan gulir ke **Jelajahi Semua Ulasan**.
2. Pilih sentimen **Negatif**, biarkan semua bintang terpilih, lalu ketik `login` pada kolom **Cari kata**.
3. Baca hasilnya. Coba juga kata `masuk` atau `akun` karena pengguna bisa menjelaskan masalah yang sama dengan istilah berbeda.
4. Tekan **Reset** untuk kembali ke seluruh ulasan.

### Cara membaca angka

- **Sentimen** mengikuti nilai bintang. Bintang 1–2 masuk kelompok negatif, 3 netral, dan 4–5 positif. Isi komentar bisa berbeda dari penilaian bintangnya.
- **Topik** ditentukan dengan kata kunci. Satu ulasan yang membahas login dan gangguan aplikasi bisa masuk ke dua topik. Hitung ID ulasan unik untuk memperoleh jumlah ulasan keseluruhan.
- **Proporsi negatif per topik** membandingkan ulasan negatif dengan semua ulasan pada topik yang sama. Misalnya, jika 4 dari 5 ulasan tentang server bernilai negatif, proporsinya 80%. Periksa juga jumlah ulasannya sebelum menentukan prioritas.
- **Cakupan** terbatas pada ulasan berisi teks yang berhasil dihimpun. Angkanya dapat berbeda dari seluruh penilaian di Google Play dan tidak mewakili semua pengguna layanan.

## Pratinjau lokal

Gunakan Python 3.12 seperti pada workflow proyek. Pilih **Code → Download ZIP** di GitHub, ekstrak arsip, lalu buka terminal di folder yang berisi `README.md`. Jika sudah menggunakan Git, Anda juga bisa menjalankan dua perintah berikut sebagai pengganti unduhan ZIP.

```bash
git clone https://github.com/andrewyasin/dashboard-disdukcapil-berau.git
cd dashboard-disdukcapil-berau
```

Untuk melihat data yang sudah tersedia, jalankan server lokal dari folder utama proyek.

```bash
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Buka **[http://127.0.0.1:8000](http://127.0.0.1:8000)**. Biarkan terminal terbuka selama melihat dashboard. Tekan **Ctrl+C** untuk menghentikan server. Jika perintah `python` tidak dikenali, coba `py` di Windows atau `python3` di macOS dan Linux.

## Pembaruan data

### Di komputer

Untuk mengambil ulasan baru, jalankan perintah berikut dari **folder utama proyek** dengan koneksi internet. Skrip menggunakan jalur `docs/` relatif terhadap folder tempat perintah dijalankan.

```bash
python -m pip install -r scripts/requirements.txt
python scripts/scrape.py
```

Setelah terminal menampilkan `Selesai`, buka kembali pratinjau lokal atau muat ulang halaman. Perubahan lokal tetap berada di komputer sampai Anda mengunggahnya ke GitHub.

### Otomatis di GitHub

[Workflow Scrape ulasan berkala](.github/workflows/update.yml) menjadwalkan pemeriksaan pada menit ke-07, 22, 37, dan 52 setiap jam. Skrip biasanya meminta hingga 100 ulasan terbaru. Pada pukul 02.00–02.59 WITA dan saat dijalankan manual, skrip meminta hingga 1.000 ulasan per kueri. Pemindaian lengkap memakai bahasa Indonesia dan Inggris untuk wilayah Indonesia, urutan terbaru dan paling relevan, serta pencarian terbaru per bintang 1–5. Periksa log untuk kegagalan kueri tambahan. Cakupan publik dapat berubah dan tidak menjamin seluruh ulasan tersedia.

### Pembersihan dan penyajian

- Arsip menyimpan satu versi terbaru per `review_id`. Teks kosong disaring. Spasi dan Unicode dirapikan, pola surel, tautan, dan nomor panjang disamarkan. Kolom terakhir `isi_sumber` menyimpan teks setelah pembersihan dan penyamaran. Kolom `isi` memuat hasil normalisasi. Periksa ulang sebelum mengutip karena penyamaran otomatis tidak mencakup semua identitas.
- `data.json` memuat `reviews` untuk seluruh arsip berteks dan `sample_reviews` untuk kompatibilitas. Audit membandingkan isi, jumlah, tanggal, sentimen dan bintang dengan CSV sebelum publikasi.
- [Kamus normalisasi](scripts/normalisasi.py) diterapkan ulang dari teks sumber pada seluruh arsip setiap proses. Misalnya, “gk bsa di buka” menjadi “Tidak bisa dibuka”. Istilah yang belum dikenali dapat tetap menggunakan ejaan asal. Periksa **Teks sumber** sebelum mengutip. Balasan pengembang tidak dibakukan. Jalankan `python scripts/test_normalisasi.py` untuk menguji aturan.
- Topik dan jumlah kata dihitung ulang dari `isi` sehingga riwayat frekuensi topik dapat berubah. Bintang, sentimen berbasis bintang, dan ID tidak diubah oleh normalisasi.
- Pencarian mencakup teks sumber dan hasil normalisasi. Tabel mengelompokkan teks yang sama setelah filter tanpa membedakan kapitalisasi dan spasi berlebih. Atribut baris mengikuti ulasan terbaru dalam kelompok. Grafik menghitung ID yang berbeda, termasuk jika beberapa orang menulis hal yang sama. Jumlah penilaian Google Play berasal dari metadata aplikasi dan bisa berbeda dari jumlah komentar terarsip.

**Interval 15 menit adalah jadwal pemeriksaan.** Antrean proses, waktu impor, dan penyimpanan sementara di aplikasi pelaporan dapat menambah jeda. Waktu `last_updated` di `data.json` menunjukkan waktu pembuatan ringkasan. Untuk mengetahui kapan pemeriksaan terakhir dijalankan, lihat tab **Actions**.

### Menayangkan dashboard dari repositori sendiri

1. Buat **fork** jika ingin menggunakan proyek ini di akun GitHub Anda. Pastikan cabang utama bernama `main`. Jika menggunakan aplikasi lain, ikuti [langkah adaptasi](#adaptasi-untuk-aplikasi-lain) sebelum mengaktifkan otomatisasi.
2. Buka **Settings → Pages → Build and deployment → Source** dan pilih **GitHub Actions**. Proyek sudah menyertakan workflow penerbitan.
3. Buka **Actions** dan aktifkan workflow jika diminta. Pilih **Scrape ulasan berkala → Run workflow → main → Run workflow**.
4. Periksa hasil pekerjaan `scrape-and-update` dan `deploy-pages`. Setelah penerbitan berhasil, buka alamat situs yang tercantum di **Settings → Pages**.

Jika hasil data sama dengan arsip, workflow melewati penerbitan. Untuk penerbitan pertama atau perubahan tampilan saja, Anda dapat menunggu pembaruan data berikutnya atau ringkasan hari berikutnya.

Panduan GitHub untuk [mengatur Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) dan [menjalankan workflow manual](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow).

## Adaptasi untuk aplikasi lain

> [!IMPORTANT]
> Skrip mempertahankan riwayat ulasan. Mengganti `APP_ID` saja dapat mencampur ulasan dua aplikasi.

1. Di salinan kerja Anda, pindahkan keempat [berkas data](#berkas-data) dari `docs/` ke folder cadangan di luar proyek sebelum pengambilan pertama. Pertahankan `index.html` dan berkas pendukung tampilan.
2. Buka halaman Google Play aplikasi tujuan. Salin nilai parameter `id` sampai sebelum tanda `&` jika ada. Ganti nilai `APP_ID` di [scripts/scrape.py](scripts/scrape.py).
3. Sesuaikan kata kunci topik dan fungsi `rincian` di skrip. Perbarui judul, nama instansi, dan identitas visual di [docs/index.html](docs/index.html).
4. Jalankan skrip secara lokal. Periksa nama aplikasi, beberapa contoh ulasan, topik, dan jumlah ID unik sebelum menerbitkan. Simpan perubahan sumber dan penggantian arsip bersama agar otomatisasi memakai data yang sesuai.

## Berkas data

| Berkas | Isi dan kegunaan |
| --- | --- |
| [reviews.csv](docs/reviews.csv) | Satu baris per ulasan unik. Gunakan untuk menghitung total, rata-rata bintang, tren, dan balasan. |
| [review_kategori.csv](docs/review_kategori.csv) | Pasangan ID ulasan dan topik induk untuk analisis kelompok besar. |
| [kategori_lengkap.csv](docs/kategori_lengkap.csv) | Satu baris per pasangan ulasan dan topik terperinci. Kolom `kategori` berisi label seperti Manfaat atau Akses akun. Kolom `kategori_induk` menyimpan kelompok asal. |
| [data.json](docs/data.json) | Ringkasan dan data yang dibaca dashboard web. Grafik frekuensi di web menggunakan topik induk. |

## Google Sheets dan Looker Studio

Bagian ini opsional. Anda bisa menggunakan dashboard web tanpa Google Sheets atau Looker Studio.

1. Buat spreadsheet kosong dengan dua tab bernama `reviews` dan `kategori`.
2. Tempel satu rumus di sel **A1** pada masing-masing tab. Biarkan sel di sekitarnya kosong agar hasil impor dapat mengisi tabel. Untuk fork, ganti `andrewyasin/dashboard-disdukcapil-berau` dengan pemilik dan nama repositori Anda.

   **Tab `reviews`**

   ```text
   =IMPORTDATA("https://raw.githubusercontent.com/andrewyasin/dashboard-disdukcapil-berau/main/docs/reviews.csv")
   ```

   **Tab `kategori`**

   ```text
   =IMPORTDATA("https://raw.githubusercontent.com/andrewyasin/dashboard-disdukcapil-berau/main/docs/kategori_lengkap.csv")
   ```

3. Pastikan kolom pertama kedua tab bernama `review_id`. Di Looker Studio, gunakan konektor **Google Sheets** dan tambahkan setiap tab sebagai sumber data terpisah. Pastikan `tanggal_date` terbaca sebagai tanggal sebelum menggunakan filter periode.
4. Untuk kartu total, gunakan `COUNT_DISTINCT(review_id)` pada sumber `reviews`. Untuk grafik topik, gunakan dimensi `kategori` pada sumber `kategori` dan metrik yang sama.
5. Untuk proporsi negatif per topik, gunakan `SUM(is_negatif) / COUNT_DISTINCT(review_id)` dan format **Persen**. Sertakan seluruh sentimen dalam grafik ini agar penyebut tetap mencakup semua ulasan pada tiap topik.

Jadwal GitHub hanya memperbarui berkas repositori. Spreadsheet, pemicu Apps Script, dan laporan Looker Studio terpisah dari repositori. Saat membuat fork, atur sendiri jadwal penyegaran spreadsheet jika diperlukan.

## Jika terjadi kendala

| Gejala | Langkah pemeriksaan |
| --- | --- |
| Grafik kosong saat membuka file HTML | Jalankan [server lokal](#pratinjau-lokal) dan buka alamat HTTP agar browser dapat memuat `data.json`. |
| Python menampilkan `ModuleNotFoundError` | Pasang dependensi dengan `python -m pip install -r scripts/requirements.txt` dari folder utama menggunakan Python yang sama. |
| Data web belum berubah | Periksa log **Actions**, perubahan berkas di `docs/`, lalu status `deploy-pages`. |
| Jumlah kemunculan topik lebih besar dari jumlah ulasan | Gunakan ID unik untuk total ulasan. Satu ulasan dapat membahas beberapa topik. |
| Grafik proporsi selalu 100% | Periksa apakah filter negatif juga membatasi penyebut. Lepaskan filter sentimen dari grafik proporsi. |

## Privasi dan penggunaan

Periksa isi ulasan dan balasan sebelum memublikasikan ulang. Teks bebas dapat memuat informasi pribadi meskipun nama akun tidak disertakan dalam CSV. Utamakan data agregat jika pembaca hanya membutuhkan statistik.

### Lisensi

Bebas digunakan dan dimodifikasi untuk keperluan pemerintahan daerah di Indonesia.

Dibuat oleh **Diskominfo Kabupaten Berau** · Kalimantan Timur

