from models.pelukis import Pelukis
from models.klien import Klien
from models.pesanan_digital import PesananDigital
from models.pesanan_fisik import PesananFisik
from models.sertifikat import SertifikatHakCipta


def main():
    # --- Setup akun ---
    andi = Pelukis("Andi", "andi@mail.com", "rahasia123")
    budi = Klien("Budi", "budi@mail.com", "rahasia456")

    # --- Login (Abstraction: proses login sama untuk semua User) ---
    andi.login("rahasia123")
    budi.login("rahasia456")

    andi.dashboard()
    budi.dashboard()

    # --- Klien ajukan pesanan digital ---
    pesanan1 = PesananDigital(
        pelukis=andi, klien=budi, harga_dasar=500_000,
        jenis_lisensi="personal", resolusi_dpi=300, format_file="png",
    )
    budi.ajukan_pesanan(pesanan1)
    andi.terima_pesanan(pesanan1)

    # --- Alur pembayaran & progres ---
    budi.bayar_dp(pesanan1)
    andi.update_progres(pesanan1, "Sketsa")
    andi.update_progres(pesanan1, "Pewarnaan")
    andi.update_progres(pesanan1, "Finishing")
    budi.bayar_pelunasan(pesanan1)

    # --- Penyerahan karya: di sinilah Polymorphism kejalan ---
    pesanan1.proses_penyerahan_karya()

    # --- Sertifikat hak cipta ---
    SertifikatHakCipta(pesanan1).terbitkan()

    # --- Slot pelukis terbuka lagi ---
    andi.selesaikan_pesanan(pesanan1)

    andi.dashboard()
    budi.dashboard()

    # --- Bonus: contoh pesanan fisik, biar Polymorphism-nya kelihatan beda ---
    print("\n" + "=" * 50)
    print("Contoh kedua: pesanan fisik")
    print("=" * 50)

    pesanan2 = PesananFisik(
        pelukis=andi, klien=budi, harga_dasar=750_000,
        jenis_lisensi="commercial", alamat_kirim="Jl. Melati No. 10, Ponorogo",
    )
    budi.ajukan_pesanan(pesanan2)
    andi.terima_pesanan(pesanan2)
    budi.bayar_dp(pesanan2)
    andi.update_progres(pesanan2, "Sketsa")
    andi.update_progres(pesanan2, "Pewarnaan")
    andi.update_progres(pesanan2, "Finishing")
    budi.bayar_pelunasan(pesanan2)
    pesanan2.proses_penyerahan_karya()  # method sama, hasil beda (Polymorphism)
    SertifikatHakCipta(pesanan2).terbitkan()
    andi.selesaikan_pesanan(pesanan2)


if __name__ == "__main__":
    main()
