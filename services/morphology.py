"""Operasi morfologi (OpenCV) pada MASK biner segmentasi."""
import base64
import cv2
import numpy as np

OPERATIONS = {"erosion": cv2.MORPH_ERODE, "dilation": cv2.MORPH_DILATE,
              "opening": cv2.MORPH_OPEN, "closing": cv2.MORPH_CLOSE}


def decode_image(data: bytes):
    img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("File bukan gambar yang valid.")
    return img


def make_binary(bgr, sumber="mask", invert=False):
    """sumber='mask': gambar sudah mask hitam-putih (ambang 127).
    sumber='foto'  : foto biasa -> mask uji dengan Otsu (hanya untuk mencoba)."""
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    if sumber == "foto":
        _, b = cv2.threshold(cv2.GaussianBlur(gray, (5, 5), 0), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    else:
        _, b = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
    return cv2.bitwise_not(b) if invert else b


def apply_morphology(binary, operation="opening", kernel_size=5, iterations=1):
    if operation not in OPERATIONS:
        raise ValueError("Operasi morfologi tidak dikenal.")
    if kernel_size not in (3, 5, 7):
        raise ValueError("Ukuran kernel harus 3, 5, atau 7.")
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
    return cv2.morphologyEx(binary, OPERATIONS[operation], kernel, iterations=max(1, min(int(iterations), 10)))


def to_data_url(img):
    return "data:image/png;base64," + base64.b64encode(cv2.imencode(".png", img)[1]).decode()


def process(data: bytes, operasi, kernel_size, iterasi, sumber="mask", invert=False):
    binary = make_binary(decode_image(data), sumber, invert)
    before = int(np.count_nonzero(binary))
    out = {"sebelum": to_data_url(binary), "piksel_sebelum": before}
    if operasi == "semua":
        out["semua"] = {}
        for op in OPERATIONS:
            r = apply_morphology(binary, op, kernel_size, iterasi)
            out["semua"][op] = {"gambar": to_data_url(r), "piksel": int(np.count_nonzero(r))}
        return out
    r = apply_morphology(binary, operasi, kernel_size, iterasi)
    out.update(sesudah=to_data_url(r), piksel_sesudah=int(np.count_nonzero(r)))
    return out
