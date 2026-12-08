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

HEALTHY_CLASS_ID = 7      
LEAF_CLASS_ID = None      

# ---- Informasi 8 kelas (7 penyakit + 1 daun sehat) ----
DISEASE_INFO = [
    {
        "kelas_id": 0,
        "slug": "anthracnose",
        "nama": "Antraknosa (Anthracnose)",
        "nama_ilmiah": "Colletotrichum gloeosporioides",
        "kategori": "Jamur",
        "deskripsi": "Antraknosa merupakan penyakit tanaman mangga yang disebabkan oleh jamur dan dapat menyerang berbagai bagian tanaman, terutama daun, ranting, bunga, dan buah. Penyakit ini umumnya ditandai dengan munculnya bercak berwarna cokelat hingga kehitaman pada jaringan tanaman. Pada daun, bercak dapat berkembang dan menyatu sehingga menyebabkan bagian daun mengering.",
        "gejala": [
            "Muncul bercak kecil berwarna cokelat tua hingga hitam.",
            "Bentuk bercak tidak beraturan dan dapat memiliki bagian tengah berwarna abu-abu kecokelatan.",
            "Bercak dapat membesar dan menyatu dengan bercak lainnya.",
            "Bagian daun yang terserang mengalami perubahan warna menjadi cokelat atau kehitaman.",
            "Pada serangan berat, jaringan daun mengering, retak, dan dapat mengalami kerusakan."
        ],
        "penyebab": "Disebabkan oleh jamur Colletotrichum gloeosporioides. Perkembangan dan penyebarannya didukung oleh kondisi lingkungan yang lembap dan percikan air hujan yang membawa spora jamur.",
        "bagian_terserang": ["Daun", "Tangkai daun", "Ranting dan cabang muda", "Bunga", "Buah"]
    },
    {
        "kelas_id": 1,
        "slug": "bacterial-canker",
        "nama": "Kanker Bakteri (Bacterial Canker)",
        "nama_ilmiah": "Xanthomonas campestris pv. mangiferaeindicae",
        "kategori": "Bakteri",
        "deskripsi": "Bacterial Canker merupakan penyakit pada tanaman mangga yang disebabkan oleh bakteri. Penyakit ini ditandai dengan munculnya bercak atau luka pada jaringan tanaman. Pada daun, gejalanya berupa bercak berwarna gelap yang umumnya berbentuk bersudut dan dapat dikelilingi oleh area kekuningan. Pada kondisi serangan berat, bercak dapat menyatu dan menyebabkan kerusakan jaringan daun.",
        "gejala": [
            "Muncul bercak kecil berwarna cokelat tua hingga hitam.",
            "Bercak umumnya berbentuk bersudut karena perkembangannya dibatasi oleh tulang daun.",
            "Beberapa bercak dapat dikelilingi lingkaran atau area berwarna kuning.",
            "Bercak dapat terlihat menonjol atau seperti luka pada permukaan daun.",
            "Pada serangan berat, bercak menyatu dan daun dapat menguning serta gugur."
        ],
        "penyebab": "Disebabkan oleh bakteri Xanthomonas campestris pv. mangiferaeindicae. Bakteri dapat menyebar melalui percikan air, hujan, serta bahan tanaman yang telah terinfeksi.",
        "bagian_terserang": ["Daun", "Tangkai daun", "Ranting dan cabang", "Buah"]
    },
    {
        "kelas_id": 2,
        "slug": "cutting-weevil",
        "nama": "Kumbang Pemotong Daun (Cutting Weevil)",
        "nama_ilmiah": "Deporaus marginatus",
        "kategori": "Hama Serangga",
        "deskripsi": "Cutting Weevil merupakan hama serangga yang menyerang tanaman mangga, terutama pada bagian daun muda dan tunas. Serangga dewasa merusak daun dengan cara memakan jaringan permukaan dan memotong bagian daun. Aktivitas pemotongan tersebut dapat menyebabkan daun muda terlepas dan jatuh ke tanah. Larvanya juga dapat hidup dan memakan jaringan di dalam daun.",
        "gejala": [
            "Terdapat bekas potongan pada bagian tepi atau pangkal daun muda.",
            "Daun terlihat terpotong dan sebagian dapat ditemukan jatuh di bawah pohon.",
            "Muncul bagian daun yang tampak terkikis atau transparan seperti jendela (windowpane).",
            "Daun muda dapat berubah menjadi cokelat, menggulung, dan mengerut.",
            "Tunas muda yang terserang dapat terlihat gundul karena kehilangan daun."
        ],
        "penyebab": "Disebabkan oleh aktivitas serangga Deporaus marginatus. Kumbang dewasa memakan dan memotong jaringan daun muda, sedangkan larvanya memakan jaringan di dalam daun.",
        "bagian_terserang": ["Daun muda", "Tunas muda", "Pucuk tanaman"]
    },
    {
        "kelas_id": 3,
        "slug": "die-back",
        "nama": "Mati Pucuk (Die Back)",
        "nama_ilmiah": "Lasiodiplodia theobromae",
        "kategori": "Jamur",
        "deskripsi": "Die Back merupakan gangguan penyakit pada tanaman mangga yang ditandai dengan mengeringnya bagian pucuk, ranting, atau cabang secara bertahap. Gejala biasanya dimulai dari bagian ujung ranting kemudian berkembang menuju bagian bawah. Daun pada bagian yang terserang dapat berubah warna, mengering, menggulung, dan akhirnya gugur. Jika serangan berlanjut, cabang dapat mengalami kematian.",
        "gejala": [
            "Daun mengalami perubahan warna menjadi kekuningan hingga cokelat.",
            "Daun terlihat layu, menggulung, dan mengering.",
            "Daun pada pucuk atau ranting yang terserang dapat tetap menempel meskipun sudah mengering.",
            "Daun dapat gugur secara bertahap.",
            "Bagian pucuk dan ranting terlihat kering atau mati."
        ],
        "penyebab": "Dapat disebabkan oleh jamur Lasiodiplodia theobromae dan beberapa jamur penyebab mati ranting lainnya. Kondisi tanaman yang mengalami luka, kekeringan, atau tekanan lingkungan dapat meningkatkan kerentanan terhadap serangan.",
        "bagian_terserang": ["Pucuk tanaman", "Daun", "Ranting", "Cabang", "Batang"]
    },
    {
        "kelas_id": 4,
        "slug": "gall-midge",
        "nama": "Lalat Puru Daun (Gall Midge)",
        "nama_ilmiah": "Procontarinia pustulata",
        "kategori": "Hama Serangga",
        "deskripsi": "Gall Midge merupakan hama serangga berukuran kecil yang menyerang daun mangga, terutama daun muda. Serangga betina meletakkan telur pada jaringan daun. Setelah telur menetas, larva berkembang di dalam jaringan daun dan merangsang terbentuknya pembengkakan atau puru (gall). Puru tersebut tampak seperti benjolan kecil pada permukaan daun.",
        "gejala": [
            "Muncul benjolan kecil berbentuk bulat pada permukaan daun.",
            "Benjolan dapat berwarna hijau, kuning, merah, cokelat, hingga kehitaman.",
            "Puru dapat terlihat pada kedua permukaan daun.",
            "Serangan berat menyebabkan permukaan daun tidak rata dan bentuk daun berubah.",
            "Setelah serangga keluar, puru dapat meninggalkan lubang kecil pada daun.",
            "Daun yang terserang berat dapat mengalami kerusakan dan gugur."
        ],
        "penyebab": "Disebabkan oleh aktivitas larva serangga Procontarinia pustulata yang berkembang di dalam jaringan daun dan menyebabkan pembentukan puru.",
        "bagian_terserang": ["Daun muda", "Pucuk atau tunas muda"]
    },
    {
        "kelas_id": 5,
        "slug": "powdery-mildew",
        "nama": "Embun Tepung (Powdery Mildew)",
        "nama_ilmiah": "Oidium mangiferae",
        "kategori": "Jamur",
        "deskripsi": "Powdery Mildew merupakan penyakit tanaman mangga yang disebabkan oleh jamur. Penyakit ini memiliki ciri khas berupa lapisan putih menyerupai tepung pada permukaan jaringan tanaman. Serangan dapat terjadi pada daun muda, tangkai bunga, bunga, dan buah muda. Pada daun, lapisan putih dapat menyebar dan menyebabkan perubahan warna serta kerusakan jaringan.",
        "gejala": [
            "Muncul lapisan putih seperti tepung pada permukaan daun.",
            "Lapisan putih dapat terlihat pada bagian atas maupun bawah daun.",
            "Serangan dapat menyebar dan menutupi area permukaan daun.",
            "Daun yang terserang dapat mengalami perubahan warna menjadi kecokelatan.",
            "Daun muda dapat mengalami perubahan bentuk atau pertumbuhan yang tidak normal."
        ],
        "penyebab": "Disebabkan oleh jamur Oidium mangiferae. Penyebaran penyakit dapat terjadi melalui spora jamur yang terbawa oleh udara. Kondisi lingkungan tertentu, termasuk kelembapan dan cuaca yang mendukung, dapat memengaruhi perkembangan penyakit.",
        "bagian_terserang": ["Daun muda", "Tangkai bunga", "Bunga", "Buah muda"]
    },
    {
        "kelas_id": 6,
        "slug": "sooty-mould",
        "nama": "Jamur Jelaga (Sooty Mould)",
        "nama_ilmiah": "Capnodium mangiferum",
        "kategori": "Jamur",
        "deskripsi": "Sooty Mould merupakan pertumbuhan jamur berwarna hitam yang menutupi permukaan daun, ranting, dan bagian tanaman lainnya. Jamur ini tumbuh pada cairan manis atau embun madu (honeydew) yang dihasilkan oleh serangga pengisap cairan tanaman, seperti kutu daun, kutu sisik, dan kutu putih. Berbeda dengan beberapa penyakit jamur lainnya, jamur jelaga umumnya tumbuh di permukaan tanaman dan tidak langsung menginfeksi jaringan daun. Lapisan hitam yang terbentuk dapat menghalangi penerimaan cahaya sehingga mengganggu proses fotosintesis.",
        "gejala": [
            "Permukaan daun tertutup lapisan berwarna hitam atau cokelat kehitaman.",
            "Lapisan terlihat seperti jelaga atau serbuk hitam.",
            "Pertumbuhan jamur dapat menutupi sebagian hingga hampir seluruh permukaan daun.",
            "Lapisan hitam umumnya berada di permukaan dan dapat digosok atau dibersihkan.",
            "Daun yang tertutup lapisan tebal dapat mengalami penurunan kemampuan fotosintesis."
        ],
        "penyebab": "Disebabkan oleh pertumbuhan jamur jelaga pada embun madu yang dihasilkan oleh serangga pengisap cairan tanaman. Salah satu jamur yang dilaporkan pada mangga adalah Capnodium mangiferum.",
        "bagian_terserang": ["Permukaan daun", "Ranting", "Cabang", "Buah"]
    },
    {
        "kelas_id": 7,
        "slug": "daun-sehat",
        "nama": "Daun Mangga Sehat",
        "nama_ilmiah": "Mangifera indica L.",
        "kategori": "Kondisi Normal",
        "deskripsi": "Daun mangga sehat merupakan daun yang tidak menunjukkan gejala kerusakan akibat penyakit atau serangan hama. Daun umumnya memiliki warna hijau yang relatif merata, bentuk yang normal, serta permukaan yang tidak menunjukkan bercak penyakit, lapisan jamur, atau kerusakan yang mencolok. Kondisi daun sehat dapat menjadi pembanding dalam proses identifikasi terhadap daun yang menunjukkan gejala penyakit.",
        "gejala": [
            "Memiliki warna hijau yang relatif merata.",
            "Bentuk daun normal dan tidak mengalami perubahan bentuk yang mencolok.",
            "Permukaan daun relatif bersih.",
            "Tidak terlihat bercak hitam, cokelat, atau lapisan putih seperti tepung.",
            "Tidak terdapat benjolan puru atau bekas pemotongan akibat hama.",
            "Jaringan daun tidak menunjukkan gejala pengeringan atau kerusakan yang jelas."
        ],
        "penyebab": "Termasuk kategori daun yang tidak menunjukkan gejala penyakit atau kerusakan akibat hama berdasarkan pengamatan visual. Namun, tampilan daun yang sehat tidak selalu menjamin tanaman bebas dari infeksi yang belum menunjukkan gejala.",
        "bagian_terserang": ["Permukaan atas daun", "Permukaan bawah daun", "Tepi daun", "Tulang daun"]
    }
]

CLASS_NAMES = [d["nama"] for d in DISEASE_INFO]

DB_CONFIG = {"host": "127.0.0.1", "user": "root", "password": "", "database": "mangolens", "port": 3306}

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "ganti-dengan-kunci-rahasia")
    MAX_CONTENT_LENGTH = MAX_UPLOAD_MB * 1024 * 1024