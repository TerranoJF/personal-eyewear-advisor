"""
face_utils.py - inti pemrosesan wajah, dipakai SAMA PERSIS oleh training dan aplikasi.

Alur satu foto:
  foto mentah -> landmark MediaPipe -> luruskan kemiringan kepala -> crop persegi (tanpa peregangan)
  -> (a) crop 224x224 untuk model gambar, (b) fitur geometri dari landmark di ruang crop.
Semua fitur geometri berupa RASIO / terhadap ukuran wajah, jadi tidak bergantung pada ukuran foto.
"""
import numpy as np, cv2
import config as C

# ---- indeks landmark MediaPipe Face Mesh ----
FOREHEAD_TOP, CHIN = 10, 152
CHEEK_L, CHEEK_R = 234, 454
TEMPLE_L, TEMPLE_R = 54, 284
JAW_L, JAW_R = 172, 397
CHIN_L, CHIN_R = 149, 378
EYE_OUT_R, EYE_OUT_L = 33, 263        # 33 = ujung luar mata kiri-gambar, 263 = kanan-gambar
NOSE_TIP = 1
FACE_OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365,
             379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93,
             234, 127, 162, 21, 54, 103, 67, 109]

GEO_NAMES = ["length_over_cheek", "forehead_over_cheek", "jaw_over_cheek", "chin_over_jaw",
             "forehead_over_jaw", "jaw_angle", "oval_extent", "jaw_len_over_length"]
N_PROFILE = 12


# ------------------------------------------------------------------ I/O + deteksi
def imread(path):
    """Aman untuk path Windows / karakter unik. None jika file rusak."""
    try:
        return cv2.imdecode(np.fromfile(str(path), dtype=np.uint8), cv2.IMREAD_COLOR)
    except Exception:
        return None


def make_detector(model_path=None, num_faces=2):
    import mediapipe as mp
    from mediapipe.tasks import python
    from mediapipe.tasks.python import vision
    return vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=python.BaseOptions(model_asset_path=str(model_path or C.LANDMARKER)),
        output_face_blendshapes=True, num_faces=num_faces))


def detect(detector, img_bgr, max_side=1280):
    """Return dict(n_faces, lm (478x2 PIKSEL, ukuran asli), blend)."""
    import mediapipe as mp
    h, w = img_bgr.shape[:2]
    s = min(1.0, max_side / max(h, w))
    small = cv2.resize(img_bgr, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_AREA) if s < 1 else img_bgr
    res = detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(small, cv2.COLOR_BGR2RGB)))
    out = {"n_faces": len(res.face_landmarks), "lm": None, "blend": {}}
    if out["n_faces"]:
        out["lm"] = np.array([[l.x * w, l.y * h] for l in res.face_landmarks[0]], dtype=np.float64)
        if res.face_blendshapes:
            out["blend"] = {c.category_name: c.score for c in res.face_blendshapes[0]}
    return out


# ------------------------------------------------------------------ pose
def roll_deg(P):
    d = P[EYE_OUT_L] - P[EYE_OUT_R]
    return float(np.degrees(np.arctan2(d[1], d[0])))


def yaw_asym(P):
    """0 = frontal; naik jika kepala menoleh."""
    a = np.linalg.norm(P[NOSE_TIP] - P[CHEEK_L])
    b = np.linalg.norm(P[NOSE_TIP] - P[CHEEK_R])
    return float(abs(a - b) / max(a + b, 1e-9))


# ------------------------------------------------------------------ luruskan + crop persegi
def align_and_crop(img_bgr, P, size=None):
    """
    Putar agar garis mata horizontal, lalu crop PERSEGI di sekitar wajah dan resize seragam
    (satu faktor skala untuk x dan y -> proporsi wajah tidak berubah).
    Return crop BGR (size x size) dan landmark di koordinat crop.
    """
    size = size or C.CROP_SIZE
    P = P.copy()
    img = img_bgr
    face_len = float(np.linalg.norm(P[FOREHEAD_TOP] - P[CHIN]))
    side = C.CROP_SIDE_FACTOR * face_len
    pre = min(1.0, 2.0 * size / side)                 # perkecil dulu (INTER_AREA) agar tidak aliasing
    if pre < 1.0:
        img = cv2.resize(img, None, fx=pre, fy=pre, interpolation=cv2.INTER_AREA)
        P *= pre
        side *= pre
    oval = P[FACE_OVAL]
    c = oval.mean(axis=0)
    R = cv2.getRotationMatrix2D((float(c[0]), float(c[1])), roll_deg(P), 1.0)      # (2x3), meluruskan kepala
    R3 = np.vstack([R, [0, 0, 1]])
    cx, cy = c[0], c[1] - C.CROP_SHIFT_UP * side
    k = size / side
    T = np.array([[k, 0, -k * (cx - side / 2)], [0, k, -k * (cy - side / 2)], [0, 0, 1.0]])
    M = (T @ R3)[:2]
    crop = cv2.warpAffine(img, M, (size, size), flags=cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_CONSTANT, borderValue=(124, 116, 104))
    Pc = (np.hstack([P, np.ones((len(P), 1))]) @ M.T)
    return crop, Pc


# ------------------------------------------------------------------ fitur geometri (di ruang crop)
def _d(P, i, j):
    return float(np.linalg.norm(P[i] - P[j]))


def _angle(P, v, a, b):
    v1, v2 = P[a] - P[v], P[b] - P[v]
    return float(np.degrees(np.arccos(np.clip(np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2) + 1e-9), -1, 1))))


def _poly_area(p):
    x, y = p[:, 0], p[:, 1]
    return 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def geo_ratios(Pc):
    """8 rasio klasik bentuk wajah (dahi/pipi/rahang/dagu, panjang/lebar, sudut rahang, kepenuhan kontur)."""
    L, wc = _d(Pc, FOREHEAD_TOP, CHIN), _d(Pc, CHEEK_L, CHEEK_R)
    wf, wj, wch = _d(Pc, TEMPLE_L, TEMPLE_R), _d(Pc, JAW_L, JAW_R), _d(Pc, CHIN_L, CHIN_R)
    ang = 0.5 * (_angle(Pc, JAW_L, CHEEK_L, CHIN) + _angle(Pc, JAW_R, CHEEK_R, CHIN))
    jl = 0.5 * (_d(Pc, JAW_L, CHIN) + _d(Pc, JAW_R, CHIN))
    oval = Pc[FACE_OVAL]
    bbox = (oval[:, 0].max() - oval[:, 0].min()) * (oval[:, 1].max() - oval[:, 1].min())
    return np.array([L / wc, wf / wc, wj / wc, wch / wj, wf / wj, ang, _poly_area(oval) / max(bbox, 1e-9), jl / L])


def width_profile(Pc, n=N_PROFILE):
    """Lebar kontur wajah pada n ketinggian (dari dahi ke dagu), dinormalisasi dengan lebar maksimum."""
    poly = Pc[FACE_OVAL]
    ys = np.linspace(poly[:, 1].min(), poly[:, 1].max(), n + 2)[1:-1]
    q = np.roll(poly, -1, axis=0)
    widths = []
    for y in ys:
        xs = []
        for p, r in zip(poly, q):
            if (p[1] - y) * (r[1] - y) <= 0 and p[1] != r[1]:
                xs.append(p[0] + (y - p[1]) * (r[0] - p[0]) / (r[1] - p[1]))
        widths.append(max(xs) - min(xs) if len(xs) >= 2 else 0.0)
    widths = np.array(widths)
    return widths / max(widths.max(), 1e-9)


def contour_features(Pc):
    """Fitur bentuk kontur: profil lebar (12) + 8 rasio + 36 titik oval (dinormalisasi) = 92 angka."""
    oval = Pc[FACE_OVAL]
    cen = oval - oval.mean(axis=0)
    cen = cen / max(np.sqrt((cen ** 2).sum(axis=1).mean()), 1e-9)       # skala = ukuran sentroid
    return np.concatenate([width_profile(Pc), geo_ratios(Pc), cen.ravel()])


# ------------------------------------------------------------------ satu pintu: foto -> hasil
def process_image(detector, img_bgr):
    """
    Return dict:
      status : ok | tanpa_wajah | banyak_wajah | file_rusak
      crop   : crop RGB 224x224 (uint8) atau None
      geo, contour : vektor fitur atau None
      metrics: face_px, roll, yaw, jaw_open, smile
    """
    out = {"status": "file_rusak", "crop": None, "geo": None, "contour": None, "metrics": {}}
    if img_bgr is None:
        return out
    det = detect(detector, img_bgr)
    if det["n_faces"] == 0:
        out["status"] = "tanpa_wajah"
        return out
    if det["n_faces"] > 1:
        out["status"] = "banyak_wajah"
        return out
    P, b = det["lm"], det["blend"]
    out["metrics"] = {"face_px": float(np.linalg.norm(P[FOREHEAD_TOP] - P[CHIN])), "roll": roll_deg(P), "yaw": yaw_asym(P),
                      "jaw_open": float(b.get("jawOpen", 0.0)),
                      "smile": 0.5 * float(b.get("mouthSmileLeft", 0.0) + b.get("mouthSmileRight", 0.0))}
    crop_bgr, Pc = align_and_crop(img_bgr, P)
    out.update(status="ok", crop=cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2RGB), geo=geo_ratios(Pc), contour=contour_features(Pc))
    return out


def quality_report(res):
    """Pesan untuk pengguna aplikasi. Return (errors, warnings)."""
    errs, warns = [], []
    st, m = res["status"], res["metrics"]
    if st == "file_rusak":
        errs.append("File gambar tidak bisa dibaca.")
    elif st == "tanpa_wajah":
        errs.append("Wajah tidak terdeteksi.")
    elif st == "banyak_wajah":
        errs.append("Terdeteksi lebih dari satu wajah. Gunakan foto satu orang.")
    else:
        if m["face_px"] < C.MIN_FACE_PX:
            errs.append(f"Wajah terlalu kecil ({m['face_px']:.0f}px). Dekatkan kamera atau pakai foto beresolusi lebih besar.")
        if m["yaw"] > C.MAX_YAW_ERR:
            errs.append("Wajah menoleh terlalu jauh. Hadapkan wajah lurus ke kamera.")
        elif m["yaw"] > C.WARN_YAW:
            warns.append("Wajah sedikit menoleh; hasil bisa kurang akurat.")
        if abs(m["roll"]) > C.WARN_ROLL_DEG:
            warns.append("Kepala cukup miring; hasil bisa kurang akurat.")
        if m["jaw_open"] > C.WARN_JAW_OPEN:
            warns.append("Mulut terbuka dapat memanjangkan wajah; tutup mulut untuk hasil lebih akurat.")
        if m["smile"] > C.WARN_SMILE:
            warns.append("Senyum lebar dapat sedikit mengubah lebar rahang.")
    return errs, warns
