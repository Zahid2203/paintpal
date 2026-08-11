# PaintPal — Sistem Manajemen Komisi Lukisan & Hak Cipta Digital

Tugas Akhir Pemrograman Berorientasi Objek (PBO)
oleh Zahid Ahnaful Hajid Addini — 462025611086

---

## 1. Tentang Aplikasi

PaintPal adalah aplikasi yang menjembatani transaksi antara **pelukis** dan
**klien** dalam proses pemesanan lukisan kustom (commission artwork), mulai
dari pengajuan pesanan, pembayaran bertermin (DP + pelunasan), tracking
progres pengerjaan, sampai penyerahan karya dan penerbitan sertifikat hak
cipta digital.

Aplikasi ini dibangun murni sebagai studi kasus penerapan 4 pilar
Object-Oriented Programming: **Abstraction, Encapsulation, Inheritance,
dan Polymorphism**.

> **Catatan:** Pembayaran dan penerbitan sertifikat di aplikasi ini masih
> berupa **simulasi** (tidak terhubung ke payment gateway atau otoritas
> hak cipta sungguhan).

## 2. Dua Versi Aplikasi

| | `main.py` | `app.py` |
|---|---|---|
| Bentuk | CLI (Command Line) | Website (Flask) |
| Input | Hardcode di kode | Form asli dari browser |
| Fungsi | Membuktikan class-class OOP jalan benar | Dipakai sungguhan lewat browser |
| Dependency | Tidak ada (Python standar) | Flask |

Keduanya memakai **class OOP yang sama** dari folder `models/` — cuma
cara pemanggilannya beda.

## 3. Struktur Folder
