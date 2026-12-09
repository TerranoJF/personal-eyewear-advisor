"""Semua pengaturan proyek di satu tempat."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "Clean_DataSets"        # <- taruh folder kelas (Heart, Oblong, ...) di sini
PROC = ROOT / "data" / "processed"
CROPS = PROC / "crops"
MODELS = ROOT / "models"
REPORTS = ROOT / "reports"
LANDMARKER = MODELS / "face_landmarker_v2_with_blendshapes.task"
BUNDLE_PATH = MODELS / "face_shape_model.joblib"

EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
SEED = 42

# ---- crop wajah (persegi, diluruskan, TIDAK meregangkan proporsi) ----
CROP_SIZE = 224
CROP_SIDE_FACTOR = 1.6      # sisi crop = faktor x panjang wajah (dahi-dagu); memuat sedikit rambut & leher
CROP_SHIFT_UP = 0.06        # geser pusat crop ke atas (porsi sisi) agar dahi/rambut ikut

# ---- gerbang kualitas (dipakai aplikasi; saat training hanya foto tanpa/banyak wajah yang dibuang) ----
MIN_FACE_PX = 100           # panjang dahi-dagu minimum (piksel)
MAX_YAW_ERR = 0.25          # di atas ini ditolak (data bersih kita sudah dipotong di ~0.20)
WARN_YAW = 0.15
WARN_ROLL_DEG = 25.0
WARN_JAW_OPEN = 0.25
WARN_SMILE = 0.50

# ---- split & validasi ----
TEST_FOLD_SPLITS = 7        # 1 dari 7 bagian ~ 14% untuk test (held-out)
CV_FOLDS = 5                # cross-validation di sisanya
GROUP_SIM_THRESHOLD = 0.60  # kemiripan (setelah centering) untuk menganggap 2 foto "kelompok yang sama"
GROUP_MAX_FRAC = 0.02       # kelompok terbesar tidak boleh > 2% dari seluruh data (otomatis dinaikkan)

# ---- backbone gambar (fitur beku, tanpa fine-tune -> cepat di CPU) ----
BACKBONE = "efficientnet_b0"    # pilihan: efficientnet_b0 | resnet50 | convnext_tiny
