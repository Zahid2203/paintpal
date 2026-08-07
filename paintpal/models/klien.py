from .user import User


class Klien(User):
    def __init__(self, nama, email, password):
        super().__init__(nama, email, password)
        self.riwayat_pesanan = []

    def login(self, input_password: str) -> bool:
        if self._cek_password(input_password):
            print(f"[LOGIN] Selamat datang, {self.nama} (Klien)")
            return True
        print("[LOGIN] Password salah")
        return False

    def dashboard(self):
        print(f"\n=== Dashboard Klien: {self.nama} ===")
        print(f"Total pesanan: {len(self.riwayat_pesanan)}")
        for p in self.riwayat_pesanan:
            print(f"  - {p}")

    def ajukan_pesanan(self, kontrak):
        self.riwayat_pesanan.append(kontrak)
        print(f"[PESANAN] {self.nama} mengajukan pesanan {kontrak.id_pesanan}")

    def bayar_dp(self, kontrak):
        kontrak.bayar_dp()

    def bayar_pelunasan(self, kontrak):
        kontrak.bayar_pelunasan()
