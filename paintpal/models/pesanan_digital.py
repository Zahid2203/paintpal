import random

from .kontrak import KontrakPesanan, StatusTidakValidError


class PesananDigital(KontrakPesanan):
    """Pesanan lukisan media digital (file gambar)."""

    TIPE = "Digital"

    def __init__(self, pelukis, klien, harga_dasar, jenis_lisensi, resolusi_dpi, format_file):
        super().__init__(pelukis, klien, harga_dasar, jenis_lisensi)
        self.resolusi_dpi = resolusi_dpi
        self.format_file = format_file
        self.link_download = None

    def proses_penyerahan_karya(self):
        if not self.siap_diserahkan():
            raise StatusTidakValidError(
                f"{self.id_pesanan}: belum bisa diserahkan (cek status bayar & progres)."
            )
        kode = random.randint(1000, 9999)
        self.link_download = (
            f"https://paintpal-cloud.simulasi/download/{self.id_pesanan}-{kode}.{self.format_file}"
        )
        print(f"[KIRIM] {self.id_pesanan}: link download siap -> {self.link_download}")
        return self.link_download
