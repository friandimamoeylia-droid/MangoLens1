import os
import uuid
from flask import Flask, render_template, request, jsonify, url_for, abort

import config
from database import db
from services import detection, morphology

app = Flask(__name__)
app.config.from_object(config.Config)
for d in (config.UPLOAD_DIR, config.RESULT_DIR, config.MODEL_DIR):
    os.makedirs(d, exist_ok=True)

NAV = [
    ("beranda", "Beranda", "leaf", "/"),
    ("deteksi", "Deteksi Daun", "scan-search", "/deteksi"),
    ("morfologi", "Morfologi Citra", "flask-conical", "/morfologi"),
    ("informasi", "Informasi Penyakit", "book-open", "/informasi-penyakit"),
    ("riwayat", "Riwayat", "archive", "/riwayat"),
]


def find_image(name):
    """Mengembalikan URL static/<name>.(jpg|png|webp) bila fotonya sudah Anda taruh, selain itu None."""
    for ext in ("jpg", "jpeg", "png", "webp"):
        if os.path.isfile(os.path.join(app.static_folder, f"{name}.{ext}")):
            return url_for("static", filename=f"{name}.{ext}")
    return None


@app.context_processor
def inject():
    return dict(nav=NAV, foto=find_image, model_ready=detection.model_available())


def allowed(name):
    return "." in name and name.rsplit(".", 1)[1].lower() in config.ALLOWED_EXTENSIONS


@app.route("/")
def beranda():
    # Ambil ID browser untuk ringkasan
    bid = request.cookies.get("mangolens_guest_id", "")
    return render_template("beranda.html", page="beranda", ringkas=db.summary(bid), diseases=config.DISEASE_INFO)


@app.route("/deteksi")
def deteksi():
    return render_template("deteksi.html", page="deteksi")


@app.route("/hasil/<int:rid>")
def hasil_analisis(rid):
    # Pastikan yang membuka hasil adalah pemilik aslinya
    bid = request.cookies.get("mangolens_guest_id", "")
    data = db.get_riwayat(rid, bid)
    return render_template("hasil_analisis.html", page="deteksi", h=data, kembali=("/deteksi", "Analisis baru"))


@app.route("/morfologi")
def morfologi():
    mask = os.path.basename(request.args.get("mask", ""))
    if mask and not os.path.isfile(os.path.join(config.RESULT_DIR, mask)):
        mask = ""
    return render_template("morfologi.html", page="morfologi", mask=mask)


@app.route("/informasi-penyakit")
def informasi_penyakit():
    return render_template("informasi_penyakit.html", page="informasi", diseases=config.DISEASE_INFO)


@app.route("/informasi-penyakit/<slug>")
def detail_penyakit(slug):
    items = config.DISEASE_INFO
    idx = next((i for i, d in enumerate(items) if d["slug"] == slug), None)
    if idx is None:
        abort(404)
    return render_template("detail_penyakit.html", page="informasi", d=items[idx],
                           prev=items[idx - 1] if idx else None, nxt=items[idx + 1] if idx + 1 < len(items) else None)


@app.route("/riwayat")
def riwayat():
    # Filter riwayat berdasarkan ID browser
    bid = request.cookies.get("mangolens_guest_id", "")
    q, p, t = (request.args.get(k, "").strip() for k in ("q", "penyakit", "tanggal"))
    ok = db.available()
    
    items = db.list_riwayat(bid, q, p, t) if ok and bid else []
    ringkasan = db.summary(bid) if ok and bid else {"total": 0, "sehat": 0, "bergejala": 0}
    
    return render_template("riwayat.html", page="riwayat", db_ok=ok, items=items,
                           ringkas=ringkasan, diseases=config.DISEASE_INFO, q=q, p=p, t=t)


@app.route("/riwayat/<int:rid>")
def detail_riwayat(rid):
    # Validasi kepemilikan data
    bid = request.cookies.get("mangolens_guest_id", "")
    data = db.get_riwayat(rid, bid)
    
    if not data:
        abort(404) # Jika data bukan milik browser ini, tampilkan error 404
        
    return render_template("detail_riwayat.html", page="riwayat", h=data, kembali=("/riwayat", "Kembali ke riwayat"))


@app.errorhandler(404)
def not_found(_):
    return render_template("hasil_analisis.html", page="", h=None, kembali=("/", "Ke beranda")), 404


# ---------------- API ----------------
@app.post("/api/deteksi")
def api_deteksi():
    f = request.files.get("gambar")
    
    # Tangkap browser_id dari form (JS) atau dari Cookie
    bid = request.form.get("browser_id") or request.cookies.get("mangolens_guest_id")
    
    if not f or not allowed(f.filename):
        return jsonify(ok=False, message="Gunakan file gambar berformat JPG, JPEG, atau PNG."), 400
    if not detection.model_available():
        return jsonify(ok=False, model_ready=False, message=detection.MSG_BELUM), 503
        
    name = f"{uuid.uuid4().hex[:12]}.{f.filename.rsplit('.', 1)[1].lower()}"
    path = os.path.join(config.UPLOAD_DIR, name)
    f.save(path)
    
    try:
        h = detection.analyze(path)
    except detection.ModelNotReady as e:
        return jsonify(ok=False, model_ready=False, message=str(e)), 503
    except Exception as e:  # noqa
        return jsonify(ok=False, message=f"Gagal memproses gambar: {e}"), 500
        
    # Simpan hasil beserta browser_id
    rid = db.simpan_hasil(h, f.filename, bid) if db.available() else None
    return jsonify(ok=True, hasil=h, riwayat_id=rid)


@app.post("/api/morfologi")
def api_morfologi():
    data = None
    f = request.files.get("gambar")
    if f:
        if not allowed(f.filename):
            return jsonify(ok=False, message="Gunakan file gambar berformat JPG, JPEG, atau PNG."), 400
        data = f.read()
    elif request.form.get("mask_file"):  # mask hasil deteksi sebelumnya
        path = os.path.join(config.RESULT_DIR, os.path.basename(request.form["mask_file"]))
        if os.path.isfile(path):
            data = open(path, "rb").read()
            
    if not data:
        return jsonify(ok=False, message="Pilih gambar mask terlebih dahulu."), 400
        
    try:
        return jsonify(ok=True, **morphology.process(
            data, request.form.get("operasi", "opening"), int(request.form.get("kernel", 5)),
            int(request.form.get("iterasi", 1)), request.form.get("sumber", "mask"), request.form.get("invert") == "1"))
    except ValueError as e:
        return jsonify(ok=False, message=str(e)), 400

@app.route("/tentang")
def tentang():
    return render_template("tentang.html", page="tentang")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)