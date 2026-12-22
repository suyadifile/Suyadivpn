<p align="center">
  <img src="branding/suyadivpn-logo-512.png" width="120" alt="SuyadiVPN">
</p>

# SuyadiVPN

Aplikasi VPN Android untuk member **suyadi.web.id**. Dibuat ringan dan sederhana: buka, pilih config, tekan **START**. Tanpa login, tanpa iklan.

SuyadiVPN dirancang khusus untuk config **suyadi.web.id**, jadi config dari website langsung cocok dipakai di aplikasi ini.

## Unduh

**[Unduh versi terbaru](https://github.com/suyadifile/Suyadivpn/releases/latest)**

Pilih file sesuai HP:

| HP | File |
|---|---|
| Hampir semua HP 2017 ke atas (64-bit) | `SuyadiVPN-...arm64-v8a.apk` |
| HP lama (32-bit) | `SuyadiVPN-...armeabi-v7a.apk` |

Ukuran sekitar 24 MB. Jika ragu, coba `arm64-v8a` dulu; kalau gagal dipasang, pakai `armeabi-v7a`.

## Kenapa SuyadiVPN

- **Ringan.** Tampilan dibuat sederhana, tanpa animasi yang jalan terus saat tidak dipakai, dan bahasa tambahan dibuang. Dirancang agar nyaman di HP berspek kecil (RAM 4 GB ke bawah).
- **Koneksi stabil.** Memakai mesin **Xray** (VLESS, VMess, Trojan lewat WebSocket + TLS), protokol yang sama dengan server suyadi.web.id.
- **Kecepatan live.** Kecepatan download dan upload tampil langsung beserta grafik dan total pemakaian.
- **Mudah.** Satu tombol besar START / STOP. Status terhubung dan lama koneksi terlihat jelas.
- **Ikon S di notifikasi.** Sehingga mudah dikenali di bilah status.

## Website

Portal SuyadiVPN ada di **[suyadi.web.id/member](https://suyadi.web.id/member)**. Di sana kamu bisa:

- **Membeli akun premium** (VLESS, VMess, Trojan) untuk dipakai di aplikasi ini.
- **Mencoba akun trial gratis** terlebih dulu sebelum membeli.
- Mengambil config dan mengelola akun.

Belum punya akun dan ingin coba dulu? Kunjungi halaman publiknya di **[suyadi.web.id](https://suyadi.web.id)**. Di sana ada **trial gratis** untuk siapa saja yang mau mencoba.

Alurnya: ambil config dari website, salin linknya, tempel di aplikasi, lalu tekan START.

## Fitur

- START / STOP, pilihan VLESS / VMess / Trojan
- Tambah config dari clipboard, QR, file, atau manual
- Ubah Address server (Host dan SNI tetap suyadi.web.id)
- Langganan (subscription) untuk memakai link dari panel
- Halaman **Kelola config**: cari, filter, pilih, **salin link**, edit, dan hapus config
- **Bagikan ke hotspot**: HP lain yang tersambung ke hotspotmu bisa memakai koneksi VPN lewat proxy (atur proxy manual di HP tersebut)

## Cara pakai

1. Pasang APK, buka aplikasi.
2. Tekan **＋ Tambah config**, lalu tempel link config dari panel member (`vless://`, `vmess://`, atau `trojan://`).
3. Pilih config, tekan **START**, izinkan permintaan VPN dari Android.

## Catatan

Angka seperti penggunaan RAM dan kestabilan tergantung HP dan jaringan masing-masing. Jika ada masalah, laporkan lewat **Issues** di repo ini atau hubungi admin suyadi.web.id.

## Pembuat

- **Suyadi** ([@suyadifile](https://github.com/suyadifile)): pemilik dan pengembang SuyadiVPN dan website suyadi.web.id.
- Dibangun dengan bantuan Claude (Anthropic).
- Basis kode: [v2rayNG](https://github.com/2dust/v2rayNG) oleh 2dust (GPL-3.0).

## Privasi dan statistik

Aplikasi mengirim **statistik anonim** ke suyadi.web.id agar pemilik tahu berapa perangkat yang memakainya: ID acak, versi aplikasi, versi Android, jenis CPU, dan merek/model HP, paling banyak sekali sehari. **Tidak** dikirim: config, akun, situs yang dikunjungi, atau isi lalu lintas. Bisa dimatikan di **Menu → Statistik anonim**. Detail teknis: [docs/STATISTIK-API.md](docs/STATISTIK-API.md).

## Untuk developer

Repo ini berisi patch (`suyadivpn-v2rayng.patch`) di atas [v2rayNG](https://github.com/2dust/v2rayNG) (GPL-3.0) dan workflow build `.github/workflows/build-app.yml`.
Build: tab **Actions** → **Build SuyadiVPN APK** → **Run workflow**; hasilnya di tab **Releases**. Logo ada di folder `branding/`.
