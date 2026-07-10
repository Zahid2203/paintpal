from abc import ABC, abstractmethod

# 1. ABSTRACTION: Menggunakan ABC (Abstract Base Class)
class KontrakPesanan(ABC):
    def __init__(self, id_pesanan, nama_pelukis, nama_klien, harga_dasar, jenis_lisensi):
        self.id_pesanan = id_pesanan
        self.nama_pelukis = nama_pelukis
        self.nama_klien = nama_klien
        self.harga_dasar = harga_dasar
        self.jenis_lisensi = jenis_lisensi
        
        # ENKAPSULASI: Atribut private menggunakan double underscore (__)
        self.__status_pembayaran = "Belum DP (0%)"
        self.__progres_artwork = "Sketsa"

    # Abstract Method yang wajib di-override oleh subclass
    @abstractmethod
    def proses_penyerahan_karya(self, detail_penyerahan):
        pass

    # Getter untuk mengakses status pembayaran yang di-enkapsulasi
    def get_status_pembayaran(self):
        return self.__status_pembayaran

    # Setter untuk mengubah status pembayaran dengan validasi resmi
    def set_status_pembayaran(self, status_baru):
        status_valid = ["Belum DP (0%)", "Sudah DP (50%)", "Lunas (100%)"]
        if status_baru in status_valid:
            self.__status_pembayaran = status_baru
        else:
            print("Status pembayaran tidak valid!")

    # Getter untuk progres artwork
    def get_progres_artwork(self):
        return self.__progres_artwork

    # Setter untuk mengubah progres artwork
    def set_progres_artwork(self, progres_baru):
        self.__progres_artwork = progres_baru


# 2. INHERITANCE: Subclass untuk Pesanan Lukisan Fisik
class PesananFisik(KontrakPesanan):
    def __init__(self, id_pesanan, nama_pelukis, nama_klien, harga_dasar, jenis_lisensi, media, ukuran):
        # Memanggil constructor kelas induk
        super().__init__(id_pesanan, nama_pelukis, nama_klien, harga_dasar, jenis_lisensi)
        self.media = media          # Contoh: Kanvas, Akrilik
        self.ukuran = ukuran        # Contoh: 40x60 cm
        self.nomor_resi = None

    # POLYMORPHISM: Overriding method untuk pesanan fisik (memproses resi pengiriman)
    def proses_penyerahan_karya(self, detail_penyerahan):
        self.nomor_resi = detail_penyerahan
        self.set_progres_artwork("Selesai & Dikirim")
        return f"Pesanan Fisik #{self.id_pesanan} siap dikirim lewat kurir. Nomor Resi: {self.nomor_resi}"


# 3. INHERITANCE: Subclass untuk Pesanan Lukisan Digital
class PesananDigital(KontrakPesanan):
    def __init__(self, id_pesanan, nama_pelukis, nama_klien, harga_dasar, jenis_lisensi, dpi, format_file):
        # Memanggil constructor kelas induk
        super().__init__(id_pesanan, nama_pelukis, nama_klien, harga_dasar, jenis_lisensi)
        self.dpi = dpi              # Contoh: 300 DPI
        self.format_file = format_file  # Contoh: PNG, PSD
        self.secure_link = None

    # POLYMORPHISM: Overriding method untuk pesanan digital (memproses link download cloud)
    def proses_penyerahan_karya(self, detail_penyerahan):
        self.secure_link = detail_penyerahan
        self.set_progres_artwork("Selesai & Diunduh")
        return f"Pesanan Digital #{self.id_pesanan} selesai. Link Download Aman: {self.secure_link}"
