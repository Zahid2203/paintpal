from flask import Flask, render_template, request, redirect, url_for
# Mengimpor class OOP yang sudah kamu buat di folder models
from models.pesanan import PesananFisik, PesananDigital

app = Flask(__name__)

# Simulasi database sementara menggunakan list Python untuk menyimpan objek pesanan
daftar_pesanan = [
    PesananDigital(
        id_pesanan="001", 
        nama_pelukis="Zahid Ahnaful", 
        nama_klien="Alice", 
        harga_dasar=500000, 
        jenis_lisensi="Commercial Use", 
        dpi=300, 
        format_file="PNG"
    ),
    PesananFisik(
        id_pesanan="002", 
        nama_pelukis="Zahid Ahnaful", 
        nama_klien="Bob", 
        harga_dasar=1200000, 
        jenis_lisensi="Personal Use", 
        media="Kanvas", 
        ukuran="40x60 cm"
    )
]

# Route Utama: Menampilkan semua antrean pesanan
@app.route('/')
def index():
    return render_template('index.html', pesanan_list=daftar_pesanan)

# Route Detail: Menampilkan detail satu pesanan dan memproses penyerahan karya (Polymorphism)
@app.route('/pesanan/<id_pesanan>', methods=['GET', 'POST'])
def detail(id_pesanan):
    # Mencari pesanan berdasarkan ID
    pesanan = next((p for p in daftar_pesanan if p.id_pesanan == id_pesanan), None)
    
    if not pesanan:
        return "Pesanan tidak ditemukan", 404

    if request.method == 'POST':
        # Mengambil input data penyerahan dari form HTML
        detail_input = request.form.get('detail_penyerahan')
        # Memanggil method polymorphism & mengubah status pembayaran lewat enkapsulasi
        pesanan.proses_penyerahan_karya(detail_input)
        pesanan.set_status_pembayaran("Lunas (100%)")
        return redirect(url_for('detail', id_pesanan=id_pesanan))

    return render_template('detail.html', pesanan=pesanan)

if __name__ == '__main__':
    # debug=True membuat Flask auto-reload setiap kamu simpan file di Neovim
    app.run(debug=True)
