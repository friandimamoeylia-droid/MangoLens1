# MangoLens

Website analisis penyakit daun mangga (Flask + Tailwind CSS + Lucide + OpenCV + MySQL).

## Menjalankan (Windows + Laragon)
1. Taruh folder ini di `C:\laragon\www\MangoLens`.
2. Buka Laragon -> Terminal:
   ```
   cd C:\laragon\www\MangoLens
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt --default-timeout=300 --retries 10
   python app.py
   ```
3. Buka http://127.0.0.1:5000 (HP: http://IP-LAPTOP:5000 di Wi-Fi yang sama).
   Perlu internet karena Tailwind, Lucide, dan font dimuat dari CDN.

## Database (opsional dulu)
Start MySQL di Laragon, buka phpMyAdmin, Import `database/schema.sql`.
Pengaturan koneksi ada di `config.py` (`DB_CONFIG`). Tanpa database, website tetap jalan; riwayat kosong.

## Foto
- Hero beranda: `static/images/hero-daun.jpg`
- Foto penyakit: `static/images/penyakit/kelas-1.jpg` ... `kelas-7.jpg`, `daun-sehat.jpg` (jpg/png/webp)
Jika file belum ada, ilustrasi daun dipakai sebagai pengganti.

## Menghubungkan model YOLO
1. Salin `best.pt` ke `models/` (harus model *segmentation*, mis. yolo11n-seg).
2. Isi `DISEASE_INFO`, `HEALTHY_CLASS_ID`, `LEAF_CLASS_ID` di `config.py` sesuai kelas model.
3. `pip install ultralytics`.
