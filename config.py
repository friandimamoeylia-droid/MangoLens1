"""Konfigurasi pusat MangoLens."""
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "static", "uploads")
RESULT_DIR = os.path.join(BASE_DIR, "static", "results")
MODEL_DIR = os.path.join(BASE_DIR, "models")

# ---- Model YOLO Segmentation ----
MODEL_PATH = os.path.join(MODEL_DIR, "best.pt")
CONFIDENCE_THRESHOLD = 0.25
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}
MAX_UPLOAD_MB = 10

HEALTHY_CLASS_ID = 5     # Healthy
LEAF_CLASS_ID = None     # model tidak punya kelas "seluruh daun" -> pakai perkiraan warna


def _info(i, nama, slug, ilmiah="Belum diisi", kategori="Belum diisi", sehat=False):
    return {
        "kelas_id": i,
        "slug": slug,
        "nama": nama,
        "nama_ilmiah": ilmiah,
        "kategori": "Kondisi normal" if sehat else kategori,
        "deskripsi": "Deskripsi singkat belum diisi.",
        "gejala": ["Belum diisi."],
        "penyebab": "Belum diisi.",
        "pengendalian": ["Belum diisi."],
        "bagian_terserang": ["Belum diisi"],
    }


# URUTAN WAJIB SAMA DENGAN ID KELAS DI MODEL (0-7)
DISEASE_INFO = [
    _info(0, "Anthracnose",      "anthracnose",      "Colletotrichum gloeosporioides", "Penyakit jamur"),
    _info(1, "Bacterial Canker", "bacterial-canker", "Xanthomonas citri pv. mangiferaeindicae", "Penyakit bakteri"),
    _info(2, "Cutting Weevil",   "cutting-weevil",   "Deporaus marginatus", "Hama serangga"),
    _info(3, "Die Back",         "die-back",         "Lasiodiplodia theobromae", "Penyakit jamur"),
    _info(4, "Gall Midge",       "gall-midge",       "Belum diisi", "Hama serangga"),
    _info(5, "Healthy",          "daun-sehat",       "-", sehat=True),
    _info(6, "Powdery Mildew",   "powdery-mildew",   "Oidium mangiferae", "Penyakit jamur"),
    _info(7, "Sooty Mould",      "sooty-mould",      "Belum diisi", "Penyakit jamur"),
]
CLASS_NAMES = [d["nama"] for d in DISEASE_INFO]

# ---- MySQL Laragon (user root, password kosong) ----
DB_CONFIG = {"host": "127.0.0.1", "user": "root", "password": "", "database": "mangolens", "port": 3306}


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "ganti-dengan-kunci-rahasia")
    MAX_CONTENT_LENGTH = MAX_UPLOAD_MB * 1024 * 1024