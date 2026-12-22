# Statistik aplikasi SuyadiVPN → suyadi.web.id

Aplikasi mengirim ping anonim ke server supaya admin bisa melihat berapa perangkat yang memasang dan memakai aplikasi.

## Endpoint yang harus dibuat di website

`POST https://suyadi.web.id/api/app/ping` dengan body JSON:

```json
{
  "install_id": "3f2b8c1e-....",     // ID acak per pemasangan (bukan ID perangkat)
  "event": "install",                // "install" (pertama kali) atau "open"
  "app_version": "2.4.7",
  "version_code": 2047,
  "package": "id.web.suyadi.vpn",
  "android_sdk": 34,
  "abi": "arm64-v8a",
  "device": "Xiaomi 23021RAA2Y"
}
```

Balasan: HTTP `200` dengan body bebas (misal `{"ok":true}`). Kode selain 2xx dianggap gagal dan aplikasi mencoba lagi saat dibuka berikutnya.

Aplikasi mengirim paling banyak sekali per ±20 jam, jadi satu perangkat aktif = sekitar satu baris/ping per hari.

## Yang TIDAK dikirim
Config VPN, akun/UUID/password, alamat server tujuan, riwayat situs, isi lalu lintas, IMEI, nomor telepon, atau ID iklan.
Pengguna bisa mematikannya: **Menu → Statistik anonim**.

## Tabel (contoh MySQL)
Lihat `server-example/schema.sql`. Satu baris per `install_id`; `first_seen` dan `last_seen` diperbarui tiap ping.

## Contoh endpoint
`server-example/python/` (Python: Flask atau FastAPI, SQLite, tanpa pustaka tambahan): `app_stats.py` (inti), `flask_stats.py`, `fastapi_stats.py`. Halaman admin bawaan ditolak sampai `is_admin()` / `require_admin()` diisi dengan login admin yang sudah ada.

Contoh PHP:
`server-example/ping.php` (PHP + MySQL). Kalau website memakai bahasa lain, logikanya sama:
1. Validasi: `install_id` berupa UUID, panjang field dibatasi.
2. Batasi laju per IP (misal 30 permintaan/menit) supaya tidak dibanjiri.
3. `INSERT ... ON DUPLICATE KEY UPDATE` berdasarkan `install_id`.

## Yang ditampilkan di panel admin
Contoh query (lihat juga `server-example/queries.sql`):
- Total pemasangan = jumlah baris
- Aktif hari ini / 7 hari / 30 hari = `last_seen` dalam rentang tsb
- Sebaran versi aplikasi, jenis CPU (ABI), dan versi Android

## Catatan akurasi
- Angka bersifat perkiraan: orang yang mematikan statistik, memasang tanpa pernah online, atau menghapus data aplikasi (yang membuat ID baru) tidak terhitung tepat.
- Endpoint ini terbuka (tanpa login), jadi siapa pun bisa mengirim ping palsu. Batasan laju dan validasi mengurangi, tapi tidak menghilangkan, kemungkinan itu.
