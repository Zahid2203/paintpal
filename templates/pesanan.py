"""
models/pesanan.py

Model pesanan komisi lukisan untuk PaintPal, memisahkan alur bisnis
antara karya Digital Art dan Lukisan Fisik lewat abstraksi dan
polimorfisme.

Struktur:
- KontrakPesanan (abstract base class)
    -> PesananFisik
    -> PesananDigital

Setiap subclass mengimplementasikan caranya sendiri untuk:
- hitung_total_biaya()   : biaya bisa beda (fisik ada ongkir, digital
                            ada biaya lisensi/hak cipta)
- generate_kontrak()     : isi dokumen kontrak beda antara fisik & digital
- deskripsi_pengiriman() : fisik dikirim barang, digital dikirim file

Enkapsulasi diterapkan dengan atribut privat (name-mangled, prefix __)
yang hanya bisa diubah lewat method/property yang menjaga validitas
data (misal status pesanan tidak bisa loncat sembarangan).
"""

from abc import ABC, abstractmethod
from datetime import datetime
from enum import Enum


class StatusPesanan(Enum):
    MENUNGGU_PEMBAYARAN = "menunggu_pembayaran"
    DIKERJAKAN = "dikerjakan"
    SELESAI = "selesai"
    DIBATALKAN = "dibatalkan"

    # untuk PesananFisik
    DIKIRIM = "dikirim"

    # untuk PesananDigital
    FILE_DIKIRIM = "file_dikirim"


# Alur status yang diperbolehkan (mencegah lompat status sembarangan)
_TRANSISI_VALID = {
    StatusPesanan.MENUNGGU_PEMBAYARAN: {StatusPesanan.DIKERJAKAN, StatusPesanan.DIBATALKAN},
    StatusPesanan.DIKERJAKAN: {StatusPesanan.SELESAI, StatusPesanan.DIBATALKAN},
    StatusPesanan.SELESAI: {StatusPesanan.DIKIRIM, StatusPesanan.FILE_DIKIRIM},
    StatusPesanan.DIKIRIM: set(),
    StatusPesanan.FILE_DIKIRIM: set(),
    StatusPesanan.DIBATALKAN: set(),
}


class KontrakPesanan(ABC):
    """
    Kontrak/abstraksi dasar untuk semua jenis pesanan komisi.

    Kelas ini tidak boleh diinstansiasi langsung -- setiap pesanan
    HARUS berupa PesananFisik atau PesananDigital (atau subclass lain
    di masa depan), sehingga setiap jenis pesanan wajib mendefinisikan
    caranya sendiri menghitung biaya dan membuat kontrak.
    """

    def __init__(self, id_pesanan, artist, client, judul_karya, harga_dasar):
        if artist.role != "artist":
            raise ValueError("User yang ditunjuk sebagai artist harus memiliki role 'artist'.")
        if client.role != "client":
            raise ValueError("User yang memesan harus memiliki role 'client'.")
        if harga_dasar <= 0:
            raise ValueError("Harga dasar pesanan harus lebih dari 0.")

        self._id_pesanan = id_pesanan
        self._artist = artist
        self._client = client
        self._judul_karya = judul_karya
        self.__harga_dasar = harga_dasar  # privat: hanya diubah lewat method terkontrol
        self.__status = StatusPesanan.MENUNGGU_PEMBAYARAN
        self._dibuat_pada = datetime.now()
        self._riwayat_status = [self.__status]

    # ------------------------------------------------------------------
    # Properti baca-saja untuk data inti (enkapsulasi)
    # ------------------------------------------------------------------
    @property
    def id_pesanan(self):
        return self._id_pesanan

    @property
    def artist(self):
        return self._artist

    @property
    def client(self):
        return self._client

    @property
    def judul_karya(self):
        return self._judul_karya

    @property
    def harga_dasar(self):
        return self.__harga_dasar

    @property
    def status(self):
        return self.__status

    # ------------------------------------------------------------------
    # Perubahan status yang dijaga (guarded state transition)
    # ------------------------------------------------------------------
    def ubah_status(self, status_baru: StatusPesanan):
        if status_baru not in _TRANSISI_VALID.get(self.__status, set()):
            raise ValueError(
                f"Transisi status tidak valid: {self.__status.value} -> {status_baru.value}"
            )
        self.__status = status_baru
        self._riwayat_status.append(status_baru)

    def riwayat_status(self):
        return [s.value for s in self._riwayat_status]

    # ------------------------------------------------------------------
    # Method abstrak: WAJIB diimplementasikan tiap subclass (polimorfisme)
    # ------------------------------------------------------------------
    @abstractmethod
    def hitung_total_biaya(self):
        """Menghitung total biaya pesanan (harga dasar + biaya khusus jenisnya)."""
        raise NotImplementedError

    @abstractmethod
    def generate_kontrak(self):
        """Menghasilkan teks/isi kontrak sesuai jenis pesanan."""
        raise NotImplementedError

    @abstractmethod
    def deskripsi_pengiriman(self):
        """Menjelaskan bagaimana hasil karya diserahkan ke client."""
        raise NotImplementedError

    # ------------------------------------------------------------------
    # Perilaku bersama (shared behaviour, bukan abstrak)
    # ------------------------------------------------------------------
    def ringkasan(self):
        return (
            f"[{self._id_pesanan}] '{self._judul_karya}' "
            f"oleh {self._artist.username} untuk {self._client.username} "
            f"| status: {self.__status.value} "
            f"| total: Rp{self.hitung_total_biaya():,.0f}"
        )

    def __repr__(self):
        return f"<{self.__class__.__name__} id={self._id_pesanan} status={self.__status.value}>"


class PesananFisik(KontrakPesanan):
    """Pesanan lukisan fisik yang perlu dicetak/dilukis di atas kanvas dan dikirim."""

    BIAYA_PACKING = 25_000

    def __init__(self, id_pesanan, artist, client, judul_karya, harga_dasar,
                 alamat_pengiriman, ukuran_kanvas_cm, ongkos_kirim):
        super().__init__(id_pesanan, artist, client, judul_karya, harga_dasar)

        if not alamat_pengiriman or not alamat_pengiriman.strip():
            raise ValueError("Alamat pengiriman wajib diisi untuk pesanan fisik.")
        if ongkos_kirim < 0:
            raise ValueError("Ongkos kirim tidak boleh negatif.")

        self.__alamat_pengiriman = alamat_pengiriman.strip()
        self._ukuran_kanvas_cm = ukuran_kanvas_cm  # contoh: (40, 60)
        self.__ongkos_kirim = ongkos_kirim
        self._nomor_resi = None

    @property
    def alamat_pengiriman(self):
        return self.__alamat_pengiriman

    @property
    def ongkos_kirim(self):
        return self.__ongkos_kirim

    @property
    def nomor_resi(self):
        return self._nomor_resi

    def set_nomor_resi(self, nomor_resi):
        if self.status != StatusPesanan.SELESAI:
            raise ValueError("Resi hanya bisa diisi setelah lukisan selesai dikerjakan.")
        self._nomor_resi = nomor_resi
        self.ubah_status(StatusPesanan.DIKIRIM)

    # ---------------- implementasi kontrak abstrak ----------------
    def hitung_total_biaya(self):
        return self.harga_dasar + self.BIAYA_PACKING + self.__ongkos_kirim

    def generate_kontrak(self):
        lebar, tinggi = self._ukuran_kanvas_cm
        return (
            f"KONTRAK KOMISI LUKISAN FISIK\n"
            f"Pesanan   : {self.id_pesanan}\n"
            f"Artist    : {self.artist.username}\n"
            f"Client    : {self.client.username}\n"
            f"Judul     : {self.judul_karya}\n"
            f"Ukuran    : {lebar}x{tinggi} cm\n"
            f"Dikirim ke: {self.__alamat_pengiriman}\n"
            f"Total     : Rp{self.hitung_total_biaya():,.0f}\n"
            f"Catatan   : Hak cipta karya fisik tetap milik Artist kecuali "
            f"disepakati pengalihan hak cipta secara terpisah."
        )

    def deskripsi_pengiriman(self):
        status_resi = self._nomor_resi or "belum tersedia"
        return f"Dikirim via kurir fisik ke '{self.__alamat_pengiriman}' (resi: {status_resi})."


class PesananDigital(KontrakPesanan):
    """Pesanan karya seni digital berikut lisensi hak cipatnya."""

    class TipeLisensi(Enum):
        PERSONAL = "personal_use"      # hanya untuk penggunaan pribadi
        KOMERSIAL = "commercial_use"   # boleh dipakai untuk keperluan bisnis
        EKSKLUSIF = "exclusive_rights" # hak cipta penuh dialihkan ke client

    BIAYA_LISENSI = {
        TipeLisensi.PERSONAL: 0,
        TipeLisensi.KOMERSIAL: 150_000,
        TipeLisensi.EKSKLUSIF: 500_000,
    }

    def __init__(self, id_pesanan, artist, client, judul_karya, harga_dasar,
                 format_file, resolusi, tipe_lisensi: "PesananDigital.TipeLisensi"):
        super().__init__(id_pesanan, artist, client, judul_karya, harga_dasar)

        if format_file.lower() not in ("png", "jpg", "psd", "pdf", "ai"):
            raise ValueError(f"Format file tidak didukung: {format_file}")
        if tipe_lisensi not in self.BIAYA_LISENSI:
            raise ValueError("Tipe lisensi tidak valid.")

        self._format_file = format_file.lower()
        self._resolusi = resolusi  # contoh: "3000x4000"
        self.__tipe_lisensi = tipe_lisensi
        self._link_file = None
        self.__watermark_aktif = True  # watermark hilang setelah file final dikirim

    @property
    def tipe_lisensi(self):
        return self.__tipe_lisensi

    @property
    def link_file(self):
        return self._link_file

    def kirim_file_final(self, link_file):
        if self.status != StatusPesanan.SELESAI:
            raise ValueError("File final hanya bisa dikirim setelah karya selesai dikerjakan.")
        self._link_file = link_file
        self.__watermark_aktif = False
        self.ubah_status(StatusPesanan.FILE_DIKIRIM)

    # ---------------- implementasi kontrak abstrak ----------------
    def hitung_total_biaya(self):
        return self.harga_dasar + self.BIAYA_LISENSI[self.__tipe_lisensi]

    def generate_kontrak(self):
        return (
            f"KONTRAK KOMISI KARYA DIGITAL & LISENSI HAK CIPTA\n"
            f"Pesanan   : {self.id_pesanan}\n"
            f"Artist    : {self.artist.username}\n"
            f"Client    : {self.client.username}\n"
            f"Judul     : {self.judul_karya}\n"
            f"Format    : {self._format_file.upper()} ({self._resolusi})\n"
            f"Lisensi   : {self.__tipe_lisensi.value}\n"
            f"Total     : Rp{self.hitung_total_biaya():,.0f}\n"
            f"Catatan   : "
            + (
                "Hak cipta penuh dialihkan ke Client setelah pelunasan."
                if self.__tipe_lisensi == self.TipeLisensi.EKSKLUSIF
                else "Hak cipta tetap milik Artist; Client hanya memperoleh hak pakai "
                     f"sesuai lisensi '{self.__tipe_lisensi.value}'."
            )
        )

    def deskripsi_pengiriman(self):
        if self._link_file is None:
            return "File belum dikirim, preview masih memakai watermark PaintPal."
        status_wm = "aktif" if self.__watermark_aktif else "tidak aktif"
        return f"File final tersedia di '{self._link_file}' (watermark: {status_wm})."
