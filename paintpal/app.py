from flask import Flask, flash, redirect, render_template, request, session, url_for

from models.klien import Klien
from models.kontrak import StatusTidakValidError
from models.pelukis import KuotaPenuhError, Pelukis
from models.pesanan_digital import PesananDigital
from models.pesanan_fisik import PesananFisik
from models.sertifikat import SertifikatHakCipta

app = Flask(__name__)
app.secret_key = "paintpal-dev-secret-ganti-sebelum-production"

# --- "Database" sementara, semua di memory (hilang tiap server di-restart) ---
USERS = {}       # email -> Pelukis / Klien
PESANAN = {}     # id_pesanan -> KontrakPesanan
SERTIFIKAT = {}  # id_pesanan -> SertifikatHakCipta


def current_user():
    return USERS.get(session.get("email"))


def login_required(role=None):
    user = current_user()
    if not user:
        flash("Silakan login dulu.", "error")
        return None
    if role == "pelukis" and not isinstance(user, Pelukis):
        flash("Halaman ini khusus pelukis.", "error")
        return None
    if role == "klien" and not isinstance(user, Klien):
        flash("Halaman ini khusus klien.", "error")
        return None
    return user


@app.route("/")
def index():
    return render_template("index.html", user=current_user())


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        nama = request.form.get("nama", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role")

        if not nama or not email or not password or role not in ("pelukis", "klien"):
            flash("Semua field wajib diisi dengan benar.", "error")
            return redirect(url_for("register"))

        if email in USERS:
            flash("Email sudah terdaftar, silakan login.", "error")
            return redirect(url_for("register"))

        USERS[email] = Pelukis(nama, email, password) if role == "pelukis" else Klien(nama, email, password)
        flash("Akun berhasil dibuat. Silakan login.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = USERS.get(email)

        if user and user.login(password):
            session["email"] = email
            session["role"] = "pelukis" if isinstance(user, Pelukis) else "klien"
            flash(f"Selamat datang, {user.nama}.", "success")
            return redirect(url_for("dashboard"))

        flash("Email atau password salah.", "error")
        return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Kamu sudah logout.", "success")
    return redirect(url_for("index"))


@app.route("/dashboard")
def dashboard():
    user = current_user()
    if not user:
        flash("Silakan login dulu.", "error")
        return redirect(url_for("login"))

    if isinstance(user, Pelukis):
        return render_template("dashboard_pelukis.html", pelukis=user, sertifikat=SERTIFIKAT)

    daftar_pelukis = [u for u in USERS.values() if isinstance(u, Pelukis)]
    return render_template(
        "dashboard_klien.html", klien=user, daftar_pelukis=daftar_pelukis, sertifikat=SERTIFIKAT
    )


@app.route("/pesanan/ajukan", methods=["POST"])
def ajukan_pesanan():
    klien = login_required("klien")
    if not klien:
        return redirect(url_for("login"))

    pelukis = USERS.get(request.form.get("pelukis"))
    if not pelukis or not isinstance(pelukis, Pelukis):
        flash("Pelukis tidak ditemukan.", "error")
        return redirect(url_for("dashboard"))

    tipe = request.form.get("tipe")
    jenis_lisensi = request.form.get("jenis_lisensi")

    try:
        harga_dasar = float(request.form.get("harga_dasar", ""))
        if tipe == "fisik":
            kontrak = PesananFisik(
                pelukis=pelukis, klien=klien, harga_dasar=harga_dasar,
                jenis_lisensi=jenis_lisensi, alamat_kirim=request.form["alamat_kirim"],
            )
        elif tipe == "digital":
            kontrak = PesananDigital(
                pelukis=pelukis, klien=klien, harga_dasar=harga_dasar,
                jenis_lisensi=jenis_lisensi,
                resolusi_dpi=int(request.form["resolusi_dpi"]),
                format_file=request.form["format_file"],
            )
        else:
            raise ValueError("Tipe pesanan tidak valid.")
    except (ValueError, KeyError):
        flash("Data pesanan tidak lengkap atau tidak valid.", "error")
        return redirect(url_for("dashboard"))

    PESANAN[kontrak.id_pesanan] = kontrak
    klien.ajukan_pesanan(kontrak)
    pelukis.pesanan_masuk.append(kontrak)

    flash(f"Pesanan {kontrak.id_pesanan} diajukan ke {pelukis.nama}.", "success")
    return redirect(url_for("dashboard"))


@app.route("/pesanan/<id_pesanan>/terima", methods=["POST"])
def terima_pesanan(id_pesanan):
    pelukis = login_required("pelukis")
    kontrak = PESANAN.get(id_pesanan)
    if not pelukis or not kontrak or kontrak.pelukis is not pelukis:
        flash("Aksi tidak diizinkan.", "error")
        return redirect(url_for("dashboard"))

    try:
        pelukis.terima_pesanan(kontrak)
        flash(f"Pesanan {id_pesanan} diterima.", "success")
    except KuotaPenuhError as e:
        flash(str(e), "error")

    return redirect(url_for("dashboard"))


@app.route("/pesanan/<id_pesanan>/tolak", methods=["POST"])
def tolak_pesanan(id_pesanan):
    pelukis = login_required("pelukis")
    kontrak = PESANAN.get(id_pesanan)
    if pelukis and kontrak and kontrak.pelukis is pelukis:
        pelukis.tolak_pesanan(kontrak)
        flash(f"Pesanan {id_pesanan} ditolak.", "success")
    return redirect(url_for("dashboard"))


@app.route("/pesanan/<id_pesanan>/progres", methods=["POST"])
def update_progres(id_pesanan):
    pelukis = login_required("pelukis")
    kontrak = PESANAN.get(id_pesanan)
    if not pelukis or not kontrak or kontrak not in pelukis.daftar_pesanan_aktif:
        flash("Aksi tidak diizinkan.", "error")
        return redirect(url_for("dashboard"))

    try:
        pelukis.update_progres(kontrak, request.form.get("tahap", ""))
        flash(f"Progres {id_pesanan} diperbarui.", "success")
    except ValueError as e:
        flash(str(e), "error")

    return redirect(url_for("dashboard"))


@app.route("/pesanan/<id_pesanan>/bayar-dp", methods=["POST"])
def bayar_dp(id_pesanan):
    klien = login_required("klien")
    kontrak = PESANAN.get(id_pesanan)
    if not klien or not kontrak or kontrak.klien is not klien:
        flash("Aksi tidak diizinkan.", "error")
        return redirect(url_for("dashboard"))

    try:
        klien.bayar_dp(kontrak)
        flash(f"DP {id_pesanan} berhasil dibayar (simulasi).", "success")
    except StatusTidakValidError as e:
        flash(str(e), "error")

    return redirect(url_for("dashboard"))


@app.route("/pesanan/<id_pesanan>/bayar-lunas", methods=["POST"])
def bayar_lunas(id_pesanan):
    klien = login_required("klien")
    kontrak = PESANAN.get(id_pesanan)
    if not klien or not kontrak or kontrak.klien is not klien:
        flash("Aksi tidak diizinkan.", "error")
        return redirect(url_for("dashboard"))

    try:
        klien.bayar_pelunasan(kontrak)
        flash(f"Pelunasan {id_pesanan} berhasil (simulasi).", "success")
    except StatusTidakValidError as e:
        flash(str(e), "error")

    return redirect(url_for("dashboard"))


@app.route("/pesanan/<id_pesanan>/serahkan", methods=["POST"])
def serahkan_karya(id_pesanan):
    pelukis = login_required("pelukis")
    kontrak = PESANAN.get(id_pesanan)
    if not pelukis or not kontrak or kontrak not in pelukis.daftar_pesanan_aktif:
        flash("Aksi tidak diizinkan.", "error")
        return redirect(url_for("dashboard"))

    try:
        kontrak.proses_penyerahan_karya()  # Polymorphism kejalan di sini
        SERTIFIKAT[id_pesanan] = SertifikatHakCipta(kontrak).terbitkan()
        pelukis.selesaikan_pesanan(kontrak)
        flash(f"Karya {id_pesanan} diserahkan, sertifikat terbit.", "success")
    except StatusTidakValidError as e:
        flash(str(e), "error")

    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    app.run(debug=True)
