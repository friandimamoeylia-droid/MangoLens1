"""Perhitungan piksel. Persentase = piksel gejala / total piksel daun x 100."""
import cv2
import numpy as np


def estimate_leaf_mask(bgr):
    """PERKIRAAN mask daun (Otsu pada kanal saturasi). Dipakai hanya bila model
    tidak punya kelas 'seluruh daun' (config.LEAF_CLASS_ID = None). Kurang akurat
    pada latar yang berwarna."""
    sat = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)[:, :, 1]
    _, mask = cv2.threshold(sat, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    return cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k)


def count_pixels(leaf_mask, symptom_mask):
    """Area gejala dipotong agar hanya yang berada di dalam daun. Mengembalikan (statistik, mask_gejala)."""
    symptom = cv2.bitwise_and(symptom_mask, leaf_mask)
    leaf_px, sym_px = int(np.count_nonzero(leaf_mask)), int(np.count_nonzero(symptom))
    pct = round(min(sym_px / leaf_px, 1) * 100, 2) if leaf_px else 0.0
    return {"total_piksel_daun": leaf_px, "piksel_gejala": sym_px, "persentase_gejala": pct}, symptom
