# PaintPal — Sistem Manajemen Komisi Lukisan & Hak Cipta Digital

Ada dua versi di project ini:
- **`main.py`** — versi CLI, jalanin skenario hardcode buat buktiin class-nya bener (tanpa input manual).
- **`app.py`** — versi website (Flask), lengkap dengan form, login/register, dan dashboard interaktif. Class OOP di `models/` dipakai apa adanya, ga diubah — cuma "dipanggil" dari route Flask.

## Struktur folder

```
paintpal/
├── main.py                    # versi CLI (skenario hardcode)
├── app.py                     # versi website (Flask)
├── requirements.txt
├── models/
│   ├── __init__.py
│   ├── user.py                # abstract base class (Abstraction)
│   ├── pelukis.py             # subclass User (Inheritance)
│   ├── klien.py                # subclass User (Inheritance)
│   ├── kontrak.py             # abstract base pesanan (Encapsulation + Abstraction)
│   ├── pesanan_fisik.py       # subclass KontrakPesanan (Polymorphism)
│   ├── pesanan_digital.py     # subclass KontrakPesanan (Polymorphism)
│   └── sertifikat.py          # simulasi penerbitan sertifikat
├── templates/                 # HTML (Jinja2) untuk versi website
└── static/style.css           # styling versi website
```

## Cara menjalankan versi CLI

```
python main.py
```

Tidak ada dependency eksternal — murni Python standar (`abc`, `random`, `datetime`).

## Cara menjalankan versi website (di VS Code)

1. Buka folder `paintpal` di VS Code
2. Buka terminal (`` Ctrl+` ``)
3. (Sekali saja) install dependency:
   ```
   pip install -r requirements.txt
   ```
4. Jalankan servernya:
   ```
   python app.py
   ```
5. Buka browser ke **http://127.0.0.1:5000**

Coba alurnya: daftar 1 akun **Pelukis** dan 1 akun **Klien** (pakai email beda), login sebagai Klien lalu ajukan pesanan, lalu login sebagai Pelukis untuk terima & proses pesanannya.

**Catatan penting:** data disimpan di *memory* Python (dict biasa), bukan di database sungguhan. Artinya **semua data hilang setiap server di-restart**. Ini cukup untuk demo/tugas — kalau nanti mau data permanen, langkah selanjutnya adalah ganti `USERS`/`PESANAN`/`SERTIFIKAT` di `app.py` dengan database (misal SQLite).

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
