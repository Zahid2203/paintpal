from abc import ABC, abstractmethod


class User(ABC):
    """Base class untuk semua user PaintPal (Pelukis & Klien).

    Ini contoh Abstraction: sistem login cukup manggil .login(),
    tanpa perlu tau detail proses di dalam masing-masing subclass.
    """

    def __init__(self, nama: str, email: str, password: str):
        self.nama = nama
        self.email = email
        self.__password = password  # Encapsulation: password disembunyikan

    def _cek_password(self, input_password: str) -> bool:
        """Method protected (pakai underscore tunggal), cuma dipakai subclass."""
        return self.__password == input_password

    @abstractmethod
    def login(self, input_password: str) -> bool:
        """Wajib diimplementasikan tiap subclass (Abstraction + Polymorphism)."""
        raise NotImplementedError

    @abstractmethod
    def dashboard(self):
        """Tampilan dashboard beda tiap role."""
        raise NotImplementedError
