# Mr. Kost

Katalog Streamlit dengan dua halaman, Beranda dan Keranjang. Satu pesanan mencakup satu bulan sewa dan pembelian plastik per kemasan. Keranjang mengikuti sesi Streamlit. Memuat ulang tab dapat memulai sesi baru.

Saat membuka aplikasi, penghuni mengetik nama lalu mencari kos dan kamar di formulir. Pilihan kamar mengikuti kos yang dipilih. Saat checkout, aplikasi memasukkan data penghuni ke draf WhatsApp.

Setelah formulir berhasil dikirim, browser menyimpan nama, kos, dan kamar di `localStorage`. Pada kunjungan berikutnya, formulir terisi otomatis dengan data terakhir dan penghuni cukup menekan "Lanjut ke Beranda". Nama yang pernah dipakai juga muncul sebagai saran. Ketik awal nama lalu pilih saran dengan klik, sentuhan, atau tombol panah dan Enter. Pengguna lain di profil browser yang sama juga dapat melihat data ini.

## Isi proyek

- `app.py` memuat UI, navigasi, pencarian, keranjang dan pesan WhatsApp.
- `name_history.js` menangani saran nama dan data penghuni terakhir di browser.
- `rooms.py` memuat 10 kos dan 161 nomor kamar dari Daftar Properti dan Nomor Kamar.
- `products.py` berisi 15 produk satuan dan 9 paket bulanan. Penghematan dihitung dari selisih jumlah tarif satuan dan tarif paket. Saat pengguna mengetik, katalog menampilkan produk dan paket yang cocok berdasarkan nama atau isi paket.
- `style.css` berisi seluruh CSS kustom.
- `requirements.txt` memasang Streamlit 1.61.1 dan python-dotenv.
- `assets/` berisi 14 foto JPEG. Kedua ukuran plastik memakai foto yang sama. Lihat [daftar sumber](assets/SOURCES.md).
- `.streamlit/config.toml` mengaktifkan penyajian foto statis. Aplikasi menyalin foto dari `assets/` ke `static/` dan memperbarui URL saat foto berubah agar browser dapat memakai cache. Jalankan Streamlit dari direktori proyek.
- `.env.example` adalah templat kosong untuk konfigurasi lokal.
- `.gitignore` mengecualikan lingkungan Python lokal, cache, `.env` dan secrets.

## Menjalankan di Windows PowerShell

Buka terminal di folder proyek hasil clone GitHub. Jika `.env` belum ada, jalankan `Copy-Item .env.example .env` dan isi `WHATSAPP_NUMBER` di dalamnya. Gunakan Python 3.14.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Jika memakai uv, gunakan langkah berikut.

```powershell
uv venv --python 3.14 .venv
uv pip install -r requirements.txt
uv run --no-project python -m streamlit run app.py
```

Buka alamat lokal dari terminal. Port bawaan Streamlit adalah 8501.

## Sebelum menerima pesanan

Gunakan nomor WhatsApp bisnis berawalan 62 atau 08. Aplikasi mengubah awalan 08 menjadi 628. Variabel lingkungan didahulukan atas nilai di `.env`. Checkout nonaktif bila nomor kosong atau formatnya salah. Nomor tujuan terlihat oleh pelanggan pada tautan WhatsApp. Pengguna menekan Kirim di WhatsApp.

Tarif satuan mengikuti tabel halaman 2 Usulan Pendapatan Tambahan Kost Harapan 2. Katalog mengikuti gambar. Keranjang Pakaian Kotor memakai tarif simulasi Rp8.000/bulan. Dengan asumsi modal Rp40.000, lima bulan sewa menutup modal sebelum biaya lain. Setelah delapan bulan berbayar, sisa Rp24.000 sebelum perawatan, kerusakan, dan biaya lain. Sesuaikan dengan biaya aktual.

Foto web merupakan ilustrasi produk. Model dan spesifikasi fisik dapat berbeda. Hak penggunaan komersial foto belum diverifikasi. Untuk mengganti foto, simpan JPEG dengan nama yang sama atau ubah kolom gambar di products.py.

## Deploy ke Streamlit Community Cloud

1. Push kode, aset, `.streamlit/config.toml`, `static/.gitignore`, `.gitignore` dan `.env.example` ke GitHub. Simpan `.env` hanya di komputer lokal.
2. Masuk ke [Streamlit Community Cloud](https://share.streamlit.io/) dengan akses ke repositori GitHub.
3. Pilih Create app, lalu pilih opsi untuk deploy dari GitHub.
4. Pilih repositori, branch yang berisi proyek, dan main file path `app.py`.
5. Buka Advanced settings, pilih Python 3.14, lalu isi Secrets dengan `WHATSAPP_NUMBER="NOMOR_BISNIS"` di tingkat teratas. Ganti NOMOR_BISNIS dengan nomor tujuan dan pertahankan tanda kutip. Pilih Save dan Deploy.
6. Periksa hasil dengan menambahkan Sapu dan Pengki, Tempat Sampah Pedal 10 Liter, dan Plastik Sampah 50 × 60 cm. Total masing-masing satu adalah Rp42.000. Periksa tujuan dan draf WhatsApp.

[Panduan deployment Streamlit](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

## Kesesuaian dengan gambar

| Elemen | Status | Catatan |
|---|---|---|
| Header oranye, logo M dan Mr. Kost | Mirip | Huruf dan bentuk logo memakai CSS |
| Teks pencarian | Sama | Placeholder sesuai gambar |
| Ikon pencarian dan keranjang | Mirip | Ikon Material |
| Badge | Sama | Mengikuti jumlah unit, mulai dari nol |
| Judul dan nama kategori | Sama | Ejaan mengikuti gambar |
| Katalog sewa | Sama | Urutan 5, 5, 3 pada desktop |
| Kartu dan tombol Tambahkan | Mirip | Harga tampil sesuai konfirmasi |
| Foto produk | Mirip | Foto web pengganti |
| Kebutuhan Harian | Sama | Dua kartu horizontal di desktop |
| Modal dan latar buram | Mirip | Halaman native dengan panel di tengah |
| Judul Keranjang, nama dan satuan barang | Sama | Data dinamis |
| Ikon tutup dan hapus | Mirip | Ikon Material |
| Pilih Barang Lain dan Lanjut ke WhatsApp | Mirip | Teks sesuai gambar, ukuran responsif |
| Identitas font dan foto asli secara persis | Tidak bisa | File sumber asli belum tersedia |

Kontrol jumlah, tarif, subtotal per baris, total dan tampilan kosong mengikuti permintaan tambahan. Versi ponsel menggunakan dua kolom sewa dan satu kolom kebutuhan harian.
