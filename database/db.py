"""Akses MySQL (Laragon). Semua fungsi aman: bila database belum siap, hasilnya kosong, bukan error."""
import config

try:
    import pymysql
    import pymysql.cursors
except ImportError:  # paket belum terpasang
    pymysql = None

BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def _conn():
    return pymysql.connect(**config.DB_CONFIG, charset="utf8mb4",
                           cursorclass=pymysql.cursors.DictCursor, connect_timeout=2)


def available():
    if pymysql is None:
        return False
    try:
        _conn().close()
        return True
    except Exception:
        return False


def _fmt(row):
    d = row.get("dibuat_pada")
    if d:
        row["tanggal"] = f"{d.day} {BULAN[d.month - 1]} {d.year}"
        row["jam"] = d.strftime("%H:%M")
    return row


def _query(sql, args=(), one=False):
    try:
        with _conn() as conn, conn.cursor() as cur:
            cur.execute(sql, args)
            rows = cur.fetchone() if one else cur.fetchall()
        if one:
            return _fmt(rows) if rows else None
        return [_fmt(r) for r in rows]
    except Exception:
        return None if one else []


# 1. Tambah parameter browser_id
def summary(browser_id):
    row = _query("SELECT COUNT(*) AS total, COALESCE(SUM(adalah_sehat),0) AS sehat FROM riwayat_deteksi WHERE browser_id=%s", (browser_id,), one=True)
    total, sehat = (int(row["total"]), int(row["sehat"])) if row else (0, 0)
    return {"total": total, "sehat": sehat, "bergejala": total - sehat}


# 2. Tambah parameter browser_id
def list_riwayat(browser_id, q="", penyakit="", tanggal=""):
    return _query(
        """SELECT id, nama_penyakit, kelas_id, confidence, persentase_gejala, gambar_asli, dibuat_pada
           FROM riwayat_deteksi
           WHERE browser_id=%s AND (%s='' OR nama_penyakit LIKE %s) AND (%s='' OR nama_penyakit=%s) AND (%s='' OR DATE(dibuat_pada)=%s)
           ORDER BY dibuat_pada DESC LIMIT 200""",
        (browser_id, q, f"%{q}%", penyakit, penyakit, tanggal, tanggal))


# 3. Tambah parameter browser_id
def get_riwayat(rid, browser_id):
    return _query(
        """SELECT r.*, h.gambar_yolo, h.gambar_morfologi, h.gambar_akhir, h.total_piksel_daun,
                  h.piksel_gejala, h.waktu_proses, h.sumber_mask_daun
           FROM riwayat_deteksi r JOIN hasil_analisis h ON h.riwayat_id = r.id 
           WHERE r.id=%s AND r.browser_id=%s""", (rid, browser_id), one=True)


# 4. Tambah parameter browser_id
def simpan_hasil(h, nama_file, browser_id):
    """Menyimpan hasil analisis; mengembalikan id riwayat (atau None bila gagal)."""
    try:
        with _conn() as conn, conn.cursor() as cur:
            cur.execute(
                """INSERT INTO riwayat_deteksi (browser_id, nama_file, kelas_id, nama_penyakit, adalah_sehat, confidence, persentase_gejala, gambar_asli)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
                (browser_id, nama_file, h["kelas_id"], h["penyakit"] or "Tidak terdeteksi", int(h["adalah_sehat"]),
                 h["confidence"], h["persentase_gejala"], h["gambar"]["asli"]))
            rid = cur.lastrowid
            cur.execute(
                """INSERT INTO hasil_analisis (riwayat_id, gambar_yolo, gambar_morfologi, gambar_akhir,
                   total_piksel_daun, piksel_gejala, persentase_gejala, waktu_proses, sumber_mask_daun)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                (rid, h["gambar"]["yolo"], h["gambar"]["morfologi"], h["gambar"]["akhir"],
                 h["total_piksel_daun"], h["piksel_gejala"], h["persentase_gejala"], h["waktu_proses"], h["sumber_mask_daun"]))
            conn.commit()
            return rid
    except Exception:
        return None