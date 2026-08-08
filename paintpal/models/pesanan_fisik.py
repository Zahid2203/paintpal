import random

from .kontrak import KontrakPesanan, StatusTidakValidError


class PesananFisik(KontrakPesanan):
    """Pesanan lukisan media konvensional (kanvas, dsb)."""

    TIPE = "Fisik"

    def __init__(self, pelukis, klien, harga_dasar, jenis_lisensi, alamat_kirim):
        super().__init__(pelukis, klien, harga_dasar, jenis_lisensi)
        self.alamat_kirim = alamat_kirim
        self.no_resi = None

    def proses_penyerahan_karya(self):
        if not self.siap_diserahkan():
            raise StatusTidakValidError(
                f"{self.id_pesanan}: belum bisa diserahkan (cek status bayar & progres)."
            )
        self.no_resi = f"RESI{random.randint(100000, 999999)}"
        print(f"[KIRIM] {self.id_pesanan}: dikirim ke {self.alamat_kirim}, "
              f"nomor resi {self.no_resi}")
        return self.no_resi
