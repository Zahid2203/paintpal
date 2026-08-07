import datetime
import random


class SertifikatHakCipta:
    """Simulasi sertifikat hak cipta digital untuk sebuah pesanan."""

    def __init__(self, kontrak):
        self.kontrak = kontrak
        self.id_sertifikat = None
        self.tanggal_terbit = None

    def terbitkan(self):
        if self.kontrak.get_status_pembayaran() != "Lunas":
            raise ValueError("Tidak bisa terbitkan sertifikat, pembayaran belum lunas.")
        self.id_sertifikat = f"CERT-{random.randint(10000, 99999)}"
        self.tanggal_terbit = datetime.date.today().isoformat()
        print(
            f"[SERTIFIKAT] {self.id_sertifikat} terbit untuk {self.kontrak.id_pesanan} "
            f"({self.kontrak.jenis_lisensi} use), tanggal {self.tanggal_terbit}"
        )
        return self

    def __str__(self):
        return (f"Sertifikat {self.id_sertifikat} - Pesanan {self.kontrak.id_pesanan} - "
                f"Lisensi: {self.kontrak.jenis_lisensi} - Terbit: {self.tanggal_terbit}")
