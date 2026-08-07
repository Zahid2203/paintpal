from abc import ABC, abstractmethod


class StatusTidakValidError(Exception):
    """Dilempar kalau ada aksi yang melanggar urutan status yang benar."""
    pass


class KontrakPesanan(ABC):
    """Abstract superclass untuk semua jenis pesanan lukisan.

    Inheritance: diturunkan ke PesananFisik & PesananDigital.
    Encapsulation: status pembayaran & progres disembunyikan (__),
    cuma bisa diubah lewat method resmi di bawah.
    """

    _counter = 0  # buat generate id_pesanan otomatis

    def __init__(self, pelukis, klien, harga_dasar: float, jenis_lisensi: str):
        KontrakPesanan._counter += 1
        self.id_pesanan = f"PSN-{KontrakPesanan._counter:04d}"
        self.pelukis = pelukis
        self.klien = klien
        self.harga_dasar = harga_dasar
        self.jenis_lisensi = jenis_lisensi  # "personal" atau "commercial"

        self.__status_pembayaran = "Belum Bayar"
        self.__progres = "Belum Mulai"

    # ---------- Getter read-only (dipakai klien buat pantau) ----------
    def get_status_pembayaran(self) -> str:
        return self.__status_pembayaran

    def get_progres(self) -> str:
        return self.__progres

    # ---------- Method resmi buat ubah data private ----------
    def bayar_dp(self):
        if self.__status_pembayaran != "Belum Bayar":
            raise StatusTidakValidError(f"{self.id_pesanan}: DP sudah pernah dibayar.")
        self.__status_pembayaran = "DP Terbayar"
        print(f"[BAYAR] {self.id_pesanan}: DP 50% diterima.")

    def bayar_pelunasan(self):
        if self.__status_pembayaran != "DP Terbayar":
            raise StatusTidakValidError(f"{self.id_pesanan}: DP belum dibayar, tidak bisa lunas.")
        self.__status_pembayaran = "Lunas"
        print(f"[BAYAR] {self.id_pesanan}: Pelunasan diterima, status LUNAS.")

    def update_progres(self, tahap: str):
        tahap_valid = ["Sketsa", "Pewarnaan", "Finishing"]
        if tahap not in tahap_valid:
            raise ValueError(f"Tahap tidak dikenal: {tahap}. Pilihan: {tahap_valid}")
        self.__progres = tahap
        print(f"[PROGRES] {self.id_pesanan}: {tahap}")

    def siap_diserahkan(self) -> bool:
        return self.__status_pembayaran == "Lunas" and self.__progres == "Finishing"

    @abstractmethod
    def proses_penyerahan_karya(self):
        """Wajib di-override tiap subclass. Inilah titik Polymorphism-nya."""
        raise NotImplementedError

    def __str__(self):
        return (f"{self.id_pesanan} | Lisensi: {self.jenis_lisensi} | "
                f"Bayar: {self.__status_pembayaran} | Progres: {self.__progres}")
