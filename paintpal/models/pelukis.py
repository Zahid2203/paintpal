from .user import User


class KuotaPenuhError(Exception):
    """Dilempar kalau pelukis sudah punya pesanan aktif maksimal."""
    pass


class Pelukis(User):
    MAKS_PESANAN_AKTIF = 3

    def __init__(self, nama, email, password):
        super().__init__(nama, email, password)
        self.pesanan_masuk = []          # pesanan yang belum diterima/ditolak
        self.daftar_pesanan_aktif = []   # list objek KontrakPesanan

    def login(self, input_password: str) -> bool:
        if self._cek_password(input_password):
            print(f"[LOGIN] Selamat datang, {self.nama} (Pelukis)")
            return True
        print("[LOGIN] Password salah")
        return False

    def dashboard(self):
        print(f"\n=== Dashboard Pelukis: {self.nama} ===")
        print(f"Pesanan aktif: {len(self.daftar_pesanan_aktif)}/{self.MAKS_PESANAN_AKTIF}")
        for p in self.daftar_pesanan_aktif:
            print(f"  - {p}")

    def terima_pesanan(self, kontrak):
        if len(self.daftar_pesanan_aktif) >= self.MAKS_PESANAN_AKTIF:
            raise KuotaPenuhError(
                f"{self.nama} sudah punya {self.MAKS_PESANAN_AKTIF} pesanan aktif, "
                f"tidak bisa terima pesanan baru."
            )
        if kontrak in self.pesanan_masuk:
            self.pesanan_masuk.remove(kontrak)
        self.daftar_pesanan_aktif.append(kontrak)
        print(f"[PESANAN] {self.nama} menerima pesanan {kontrak.id_pesanan}")

    def tolak_pesanan(self, kontrak):
        if kontrak in self.pesanan_masuk:
            self.pesanan_masuk.remove(kontrak)
            print(f"[PESANAN] {self.nama} menolak pesanan {kontrak.id_pesanan}")

    def update_progres(self, kontrak, tahap: str):
        kontrak.update_progres(tahap)

    def selesaikan_pesanan(self, kontrak):
        """Dipanggil setelah karya diserahkan, slot kuota terbuka lagi."""
        if kontrak in self.daftar_pesanan_aktif:
            self.daftar_pesanan_aktif.remove(kontrak)
            print(
                f"[SLOT] Slot pesanan {self.nama} terbuka kembali "
                f"({len(self.daftar_pesanan_aktif)}/{self.MAKS_PESANAN_AKTIF})"
            )
