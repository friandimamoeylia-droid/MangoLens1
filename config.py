"""Konfigurasi pusat MangoLens.
Setelah menerima best.pt dan nama kelas dari teman, cukup ubah file ini."""
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "static", "uploads")
RESULT_DIR = os.path.join(BASE_DIR, "static", "results")
MODEL_DIR = os.path.join(BASE_DIR, "models")

# ---- Model YOLO Segmentation ----
MODEL_PATH = os.path.join(MODEL_DIR, "best.pt")      # letakkan best.pt di folder models/
CONFIDENCE_THRESHOLD = 0.25
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}
MAX_UPLOAD_MB = 10

# ID kelas (angka 0-7 sesuai urutan kelas di model / data.yaml teman).
# SESUAIKAN setelah file model diterima. Urutan di bawah hanya asumsi sementara.
HEALTHY_CLASS_ID = 7      # ID kelas "Daun Sehat"
LEAF_CLASS_ID = None      # isi ID kelas "seluruh daun" bila model punya; None = pakai perkiraan warna

# ---- Informasi 8 kelas (7 penyakit + 1 daun sehat) ----
# Ganti nama, deskripsi, gejala, penyebab, dan pengendalian di sini. Jangan ubah urutan/kelas_id.
def _placeholder(i, sehat=False):
    nama = "Daun Sehat" if sehat else f"Kelas Penyakit {i + 1}"
    return {
        "kelas_id": i,
        "slug": "daun-sehat" if sehat else f"kelas-{i + 1}",
        "nama": nama,
        "nama_ilmiah": "Belum diisi",
        "kategori": "Kondisi normal" if sehat else "Belum diisi",
        "deskripsi": "Deskripsi singkat akan diisi setelah nama kelas diterima.",
        "gejala": ["Belum diisi."],
        "penyebab": "Belum diisi.",
        "pengendalian": ["Belum diisi."],
        "bagian_terserang": ["Belum diisi"],
    }

DISEASE_INFO = [_placeholder(i) for i in range(7)] + [_placeholder(7, sehat=True)]
CLASS_NAMES = [d["nama"] for d in DISEASE_INFO]

# ---- MySQL Laragon (user root, password kosong) ----
DB_CONFIG = {"host": "127.0.0.1", "user": "root", "password": "", "database": "mangolens", "port": 3306}


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "ganti-dengan-kunci-rahasia")
    MAX_CONTENT_LENGTH = MAX_UPLOAD_MB * 1024 * 1024
