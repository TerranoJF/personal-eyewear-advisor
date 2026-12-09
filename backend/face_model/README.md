# Model analisis bentuk wajah (5 kelas: Heart, Oblong, Oval, Round, Square)

Folder ini menampung paket hasil pelatihan. Salin TANPA mengubah isinya (pra-pemrosesan harus identik dengan saat training):

    backend/face_model/
      src/
        config.py  face_utils.py  embedding.py  predictor.py
      models/
        face_shape_model.joblib
        face_landmarker_v2_with_blendshapes.task
        selection.json            (arsip, tidak dibaca aplikasi)

Cek dari folder `backend` dengan venv aktif:

    python -m app.face_analysis                 # memuat semua model (pertama kali mengunduh bobot EfficientNet ~20 MB)
    python -m app.face_analysis foto_saya.jpg   # memuat lalu menganalisis satu foto

Catatan:
- `.joblib` adalah pickle: hanya muat file buatanmu sendiri. `scikit-learn` harus sama dengan saat training (dipatok di `requirements-face.txt`).
- Bobot EfficientNet-B0 diunduh otomatis sekali ke cache torch (`~/.cache/torch/hub/checkpoints`). Mesin tanpa internet: salin file cache itu.
- Arsip hasil pelatihan (reports/, splits.csv, dst.) simpan di luar repo aplikasi, atau di folder terpisah seperti `docs/model/`.