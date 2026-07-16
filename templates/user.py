"""
models/user.py

Model User untuk sistem PaintPal.
Menyimpan kredensial akun (bukan password mentah) serta peran (role)
pengguna: 'artist' atau 'client'.

Catatan implementasi:
- password_hash disimpan sebagai atribut privat (name-mangled) dan
  hanya bisa diakses lewat method set_password()/check_password(),
  sehingga password plaintext tidak pernah tersimpan atau bocor
  lewat properti publik.
- role divalidasi lewat property setter agar objek User tidak pernah
  berada dalam state tidak valid (defensive programming).
"""

from werkzeug.security import generate_password_hash, check_password_hash

ROLE_ARTIST = "artist"
ROLE_CLIENT = "client"
VALID_ROLES = (ROLE_ARTIST, ROLE_CLIENT)


class User:
    """Merepresentasikan satu akun pengguna PaintPal (artist atau client)."""

    def __init__(self, id, username, role, password=None, password_hash=None):
        """
        Membuat instance User.

        Salah satu dari `password` (plaintext, akan di-hash otomatis)
        atau `password_hash` (hash yang sudah ada, misal saat load dari
        database) wajib diisi.
        """
        self.id = id
        self.username = username
        self.role = role  # lewat setter -> divalidasi

        self.__password_hash = None
        if password_hash is not None:
            self.__password_hash = password_hash
        elif password is not None:
            self.set_password(password)
        else:
            raise ValueError("Harus menyediakan 'password' atau 'password_hash'.")

    # ------------------------------------------------------------------
    # Properti: id
    # ------------------------------------------------------------------
    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, value):
        if value is None:
            raise ValueError("ID user tidak boleh kosong.")
        self._id = value

    # ------------------------------------------------------------------
    # Properti: username
    # ------------------------------------------------------------------
    @property
    def username(self):
        return self._username

    @username.setter
    def username(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Username tidak boleh kosong.")
        self._username = value.strip()

    # ------------------------------------------------------------------
    # Properti: role
    # ------------------------------------------------------------------
    @property
    def role(self):
        return self._role

    @role.setter
    def role(self, value):
        if value not in VALID_ROLES:
            raise ValueError(
                f"Role tidak valid: '{value}'. Harus salah satu dari {VALID_ROLES}."
            )
        self._role = value

    # ------------------------------------------------------------------
    # Enkapsulasi password: tidak ada getter untuk hash mentah.
    # ------------------------------------------------------------------
    def set_password(self, plain_password):
        """Hash dan simpan password baru. Password plaintext tidak disimpan."""
        if not plain_password or len(plain_password) < 8:
            raise ValueError("Password minimal 8 karakter.")
        self.__password_hash = generate_password_hash(plain_password)

    def check_password(self, plain_password):
        """Verifikasi password saat login. Mengembalikan True/False."""
        if self.__password_hash is None:
            return False
        return check_password_hash(self.__password_hash, plain_password)

    def get_password_hash(self):
        """
        Mengembalikan hash password (bukan plaintext).
        Dipakai HANYA saat menyimpan/serialisasi user ke database,
        bukan untuk ditampilkan ke client.
        """
        return self.__password_hash

    # ------------------------------------------------------------------
    # Helper role
    # ------------------------------------------------------------------
    def is_artist(self):
        return self._role == ROLE_ARTIST

    def is_client(self):
        return self._role == ROLE_CLIENT

    def to_dict(self, include_hash=False):
        """Representasi aman untuk dikirim sebagai response (tanpa hash secara default)."""
        data = {
            "id": self._id,
            "username": self._username,
            "role": self._role,
        }
        if include_hash:
            data["password_hash"] = self.__password_hash
        return data

    def __repr__(self):
        return f"<User id={self._id} username={self._username!r} role={self._role}>"
