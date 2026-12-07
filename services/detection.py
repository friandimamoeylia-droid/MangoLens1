"""Integrasi YOLO Segmentation. Aktif otomatis bila models/best.pt ada dan `ultralytics` terpasang.
Tanpa model, tidak ada hasil palsu: ModelNotReady dilempar dan antarmuka menampilkan pesannya."""
import os
import time
import uuid
import cv2
import numpy as np

import config
from services import morphology, pixel_calculation

_model = None
MSG_BELUM = "Model YOLO belum terhubung. Hasil deteksi akan tersedia setelah model training diintegrasikan."


class ModelNotReady(Exception):
    pass


def model_available():
    return os.path.isfile(config.MODEL_PATH)


def load_model():
    """Memuat model sekali (cache) dan memastikan modelnya jenis segmentation."""
    global _model
    if _model is not None:
        return _model
    if not model_available():
        raise ModelNotReady(MSG_BELUM)
    try:
        from ultralytics import YOLO
    except ImportError as e:
        raise ModelNotReady("Paket 'ultralytics' belum terpasang. Jalankan: pip install ultralytics") from e
    m = YOLO(config.MODEL_PATH)
    if getattr(m, "task", "segment") != "segment":
        raise ModelNotReady("Model ini bukan YOLO Segmentation (task: %s). Gunakan model -seg agar mask tersedia." % m.task)
    _model = m
    return _model


def predict(image_path):
    return load_model().predict(image_path, conf=config.CONFIDENCE_THRESHOLD, verbose=False)[0]


def class_name(cid):
    return config.CLASS_NAMES[cid] if 0 <= cid < len(config.CLASS_NAMES) else f"Kelas {cid}"


def get_instances(result, shape):
    """Segmentation mask per objek: [{kelas_id, nama, confidence, mask(0/255)}]."""
    h, w = shape[:2]
    out = []
    if result.masks is None:
        return out
    for i, poly in enumerate(result.masks.xy):
        if len(poly) < 3:
            continue
        m = np.zeros((h, w), np.uint8)
        cv2.fillPoly(m, [poly.astype(np.int32)], 255)
        cid = int(result.boxes.cls[i])
        out.append({"kelas_id": cid, "nama": class_name(cid), "confidence": float(result.boxes.conf[i]), "mask": m})
    return out


def union(instances, shape, include):
    m = np.zeros(shape[:2], np.uint8)
    for it in instances:
        if include(it["kelas_id"]):
            m = cv2.bitwise_or(m, it["mask"])
    return m


def make_overlay(bgr, mask, color=(40, 40, 230), alpha=0.45):
    layer = bgr.copy()
    layer[mask > 0] = color
    out = cv2.addWeighted(layer, alpha, bgr, 1 - alpha, 0)
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(out, cnts, -1, (255, 255, 255), 2)
    return out


def save_image(img, prefix):
    name = f"{prefix}_{uuid.uuid4().hex[:10]}.png"
    cv2.imwrite(os.path.join(config.RESULT_DIR, name), img)
    return f"/static/results/{name}"


def analyze(image_path):
    """YOLO -> mask gejala & mask daun -> morfologi (opening 5x5) -> hitung piksel -> simpan gambar."""
    start = time.time()
    bgr = cv2.imread(image_path)
    instances = get_instances(predict(image_path), bgr.shape)
    non_symptom = {config.HEALTHY_CLASS_ID, config.LEAF_CLASS_ID}
    symptom_raw = union(instances, bgr.shape, lambda c: c not in non_symptom)
    leaf = union(instances, bgr.shape, lambda c: c == config.LEAF_CLASS_ID) if config.LEAF_CLASS_ID is not None else None
    sumber = "model"
    if leaf is None or not leaf.any():
        leaf, sumber = pixel_calculation.estimate_leaf_mask(bgr), "perkiraan"
    cleaned = morphology.apply_morphology(symptom_raw, "opening", 5, 1)
    stats, cleaned = pixel_calculation.count_pixels(leaf, cleaned)
    top = max(instances, key=lambda d: d["confidence"]) if instances else None
    return {
        "kelas_id": top["kelas_id"] if top else None,
        "penyakit": top["nama"] if top else None,
        "adalah_sehat": bool(top and top["kelas_id"] == config.HEALTHY_CLASS_ID),
        "confidence": round(top["confidence"] * 100, 1) if top else None,
        **stats,
        "sumber_mask_daun": sumber,
        "waktu_proses": round(time.time() - start, 2),
        "gambar": {
            "asli": "/static/uploads/" + os.path.basename(image_path),
            "yolo": save_image(make_overlay(bgr, symptom_raw), "yolo"),
            "morfologi": save_image(cleaned, "mask"),
            "akhir": save_image(make_overlay(bgr, cleaned), "akhir"),
        },
    }
