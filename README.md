# Mr. Kost

Mr. Kost adalah aplikasi web bagi penghuni kos untuk menyewa perlengkapan kamar secara bulanan, seperti sapu, setrika, atau penanak nasi (_magic com_). Penghuni cukup memilih barang, memasukkannya ke keranjang, lalu melanjutkan pemesanan melalui WhatsApp.

## Cara kerja

1. Penghuni mengisi nama, kos, nomor kamar, dan tanggal jatuh tempo sewa kost.
2. Penghuni memilih barang atau paket, lalu membuka keranjang.
3. Tombol "Lanjut ke WhatsApp" membuka draf pesan berisi data penghuni, daftar barang, dan total biaya pertama.
4. Penghuni menekan Kirim di WhatsApp.

Biaya sewa pertama dihitung otomatis dari sisa masa kost, sesuai rumus di halaman FAQ. Setelah itu berlaku tarif bulanan penuh. Isi keranjang bisa hilang kalau halaman dimuat ulang.

Data penghuni terakhir tersimpan di browser (`localStorage`), jadi formulir terisi otomatis pada kunjungan berikutnya. Orang lain yang memakai profil browser yang sama juga bisa melihatnya.

Syarat dan ketentuan sewa ada di halaman FAQ (`/faq`). Halaman ini bisa dibuka lewat tautan langsung tanpa mengisi data penghuni.

## Menjalankan di komputer

Perintah berikut untuk Windows PowerShell dengan Python 3.14. Jalankan dari folder proyek.

1. Salin templat konfigurasi, lalu isi `WHATSAPP_NUMBER` di file `.env`.

   ```powershell
   Copy-Item .env.example .env
   ```

2. Pasang dependensi dan jalankan aplikasi.

   ```powershell
   py -3.14 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```

   Kalau memakai uv:

   ```powershell
   uv venv --python 3.14 .venv
   uv pip install -r requirements.txt
   uv run --no-project python -m streamlit run app.py
   ```

3. Buka alamat yang muncul di terminal, biasanya `http://localhost:8501`.

### Nomor WhatsApp

Gunakan nomor bisnis berawalan 62 atau 08. Awalan 08 otomatis diubah menjadi 628. Kalau nomornya kosong atau formatnya salah, tombol checkout tidak bisa ditekan.

Variabel lingkungan `WHATSAPP_NUMBER` didahulukan atas isi `.env`. Pelanggan bisa melihat nomor ini di tautan WhatsApp.

## Deploy ke Streamlit Community Cloud

1. Push proyek ke GitHub. Jangan sertakan `.env`.
2. Masuk ke [Streamlit Community Cloud](https://share.streamlit.io/), pilih Create app, lalu deploy dari GitHub.
3. Pilih repositori dan branch, lalu isi main file path dengan `app.py`.
4. Di Advanced settings, pilih Python 3.14 dan isi Secrets dengan nomor tujuan:

   ```toml
   WHATSAPP_NUMBER = "NOMOR_BISNIS"
   ```

5. Simpan dan deploy.
6. Tes dengan memilih tanggal jatuh tempo tepat 7 hari dari hari ini, lalu memesan masing-masing satu Sapu dan Pengki, Tempat Sampah Pedal 10 Liter, dan Plastik Sampah 50 × 60 cm. Totalnya harus Rp42.000. Pastikan nomor tujuan dan isi draf WhatsApp benar.

Lihat juga [panduan deployment Streamlit](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy).

## Isi proyek

| File                     | Isi                                                                        |
| ------------------------ | -------------------------------------------------------------------------- |
| `app.py`                 | Tampilan, pencarian, keranjang, dan pesan WhatsApp                         |
| `products.py`            | 15 produk satuan dan 9 paket, lengkap dengan harga                         |
| `rooms.py`               | 10 kos dan 161 nomor kamar                                                 |
| `faq.html`               | Isi halaman FAQ: syarat, ketentuan, dan contoh perhitungan biaya           |
| `rental.py`              | Perhitungan biaya sewa pertama                                             |
| `name_history.js`        | Saran nama dan data penghuni terakhir di browser                           |
| `style.css`              | Seluruh CSS kustom                                                         |
| `assets/`                | Foto produk, logo, ikon tab, dan font ([daftar sumber](assets/SOURCES.md)) |
| `static/`                | Salinan aset yang dibuat otomatis oleh aplikasi                            |
| `.streamlit/config.toml` | Tema dan penyajian file statis                                             |

## Mengubah katalog

Harga, produk, dan paket ada di `products.py`. Nilai hemat paket dihitung otomatis dari selisih harga satuan dan harga paket. Daftar kos dan kamar ada di `rooms.py`.

Untuk mengganti foto, simpan file JPEG atau PNG di `assets/` dengan nama yang sama, atau ubah nama filenya di `products.py`.

## Catatan harga dan foto

Tarif satuan berasal dari halaman 2 Usulan Pendapatan Tambahan Kost Harapan 2. Tarif Keranjang Pakaian Kotor (Rp8.000 per bulan) masih simulasi: dengan asumsi modal Rp40.000, modal kembali setelah lima bulan sewa, belum termasuk perawatan, kerusakan, dan biaya lain. Sesuaikan dengan biaya aktual.

Foto produk hanya ilustrasi, jadi model dan warna barang bisa berbeda. Hak penggunaan komersialnya belum diverifikasi.
