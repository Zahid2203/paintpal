# PaintPal — Sistem Manajemen Komisi Lukisan & Hak Cipta Digital

Versi CLI (backend murni) sebagai fondasi sebelum dibungkus jadi web.

## Struktur folder

```
paintpal/
├── main.py                    # entry point, simulasi alur lengkap
├── models/
│   ├── __init__.py
│   ├── user.py                # abstract base class (Abstraction)
│   ├── pelukis.py             # subclass User (Inheritance)
│   ├── klien.py                # subclass User (Inheritance)
│   ├── kontrak.py             # abstract base pesanan (Encapsulation + Abstraction)
│   ├── pesanan_fisik.py       # subclass KontrakPesanan (Polymorphism)
│   ├── pesanan_digital.py     # subclass KontrakPesanan (Polymorphism)
│   └── sertifikat.py          # simulasi penerbitan sertifikat
└── README.md
```

## Cara menjalankan di VS Code

1. Buka folder `paintpal` di VS Code (`File > Open Folder`)
2. Pastikan Python extension sudah terpasang
3. Buka terminal di VS Code (`` Ctrl+` ``)
4. Jalankan:
   ```
   python main.py
   ```
   (kalau di Mac/Linux mungkin perlu `python3 main.py`)

Tidak ada dependency eksternal — murni Python standar (`abc`, `random`, `datetime`).

## Peta 4 Pilar OOP di kode ini

| Pilar | Lokasi | Penjelasan |
|---|---|---|
| **Abstraction** | `user.py`, `kontrak.py` | `User` dan `KontrakPesanan` jadi abstract class dengan method wajib (`login()`, `proses_penyerahan_karya()`) yang detailnya disembunyikan dari pemanggil |
| **Encapsulation** | `kontrak.py` | `__status_pembayaran` dan `__progres` private, cuma bisa diubah lewat method resmi (`bayar_dp()`, `update_progres()`, dst) |
| **Inheritance** | `pelukis.py`, `klien.py` (dari `User`); `pesanan_fisik.py`, `pesanan_digital.py` (dari `KontrakPesanan`) | Subclass mewarisi atribut & method umum, tambah yang spesifik |
| **Polymorphism** | `pesanan_fisik.py` vs `pesanan_digital.py` | Method `proses_penyerahan_karya()` sama namanya, hasilnya beda (nomor resi vs link download) |

## Langkah selanjutnya (belum diimplementasi di sini)

- Validasi input dari user (saat ini semua data di-hardcode di `main.py`)
- Penyimpanan data permanen (saat ini cuma di memory, hilang tiap program ditutup)
- Bungkus jadi REST API (misal pakai Flask) buat dipakai frontend/website
