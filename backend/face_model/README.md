# Model analisis bentuk wajah

Folder ini berisi paket inferensi lima kelas: Heart, Oblong, Oval, Round, dan Square. Backend memetakan kelas tersebut ke istilah aplikasi: `hati`, `lonjong`, `oval`, `bulat`, dan `kotak`.

## Isi paket

```text
backend/face_model/
├── src/
│   ├── config.py
│   ├── face_utils.py
│   ├── embedding.py
│   └── predictor.py
└── models/
    ├── face_shape_model.joblib
    ├── face_landmarker_v2_with_blendshapes.task
    └── selection.json
```

`selection.json` adalah arsip; aplikasi tidak membacanya. File model dan kode inferensi harus tetap cocok dengan pra-pemrosesan saat training. Jangan mengedit atau mengganti file dalam paket tanpa memastikan kompatibilitasnya.

## Menyiapkan dan memeriksa

Jalankan perintah dari folder `backend` dengan virtual environment aktif. Dependensi analisis wajah bersifat tambahan:

```powershell
python -m pip install -r requirements.txt -r requirements-face.txt
python -m app.face_analysis --diagnose
python -m app.face_analysis
python -m app.face_analysis foto_saya.jpg
```

Perintah `--diagnose` memeriksa file dan modul yang dibutuhkan. Perintah tanpa argumen mencoba memuat model; dengan argumen foto, model juga menganalisis foto tersebut.

## Catatan runtime

- `face_shape_model.joblib` menggunakan pickle. Muat hanya file dari sumber tepercaya.
- Versi `scikit-learn` harus cocok dengan versi yang digunakan saat model dibuat; versi dependensi saat ini dicatat di `backend/requirements-face.txt`.
- Backbone EfficientNet dapat mengunduh bobot melalui internet saat pertama kali dimuat. Torch menyimpan bobot di cache; deployment Fly mengarahkan `TORCH_HOME` ke `/data/torch`.
- Foto wajah hanya diproses di memori oleh API dan tidak disimpan sebagai file.
- Data training dan laporan eksperimen tidak diperlukan untuk inferensi dan sebaiknya disimpan terpisah dari paket aplikasi.