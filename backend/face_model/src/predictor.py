"""
predictor.py - satu kelas untuk inferensi, dipakai CLI dan bisa dipakai langsung di aplikasi Flask kamu.

    from predictor import FaceShapePredictor
    p = FaceShapePredictor()
    r = p.predict_bgr(cv2.imread("foto.jpg"))       # r["shape"], r["confidence"], r["probs"], r["errors"], r["warnings"]
"""
import numpy as np, joblib
import config as C
import face_utils as F


class FaceShapePredictor:
    def __init__(self, bundle_path=None, detector=None):
        self.bundle = joblib.load(bundle_path or C.BUNDLE_PATH)
        self.classes = self.bundle["classes"]
        self.detector = detector or F.make_detector(num_faces=2)
        self._cnn = None
        self._E = None

    def _embed(self, crop_rgb):
        if self._cnn is None:
            import embedding as E
            self._E, self._cnn = E, E.load_backbone(self.bundle["backbone"])
        return self._E.embed(self._cnn, [crop_rgb])[0]

    def predict_bgr(self, img_bgr, return_crop=False):
        res = F.process_image(self.detector, img_bgr)
        errors, warnings = F.quality_report(res)
        out = {"ok": False, "errors": errors, "warnings": warnings, "shape": None, "confidence": None,
               "probs": {}, "top2": [], "ambiguous": False, "metrics": res["metrics"]}
        if return_crop:
            out["crop"] = res["crop"]
        if errors:
            return out
        vec = {"geo": res["geo"], "contour": res["contour"]}
        if any(c["feat"] == "emb" for c in self.bundle["components"]):
            vec["emb"] = self._embed(res["crop"])
        P = sum(w * c["estimator"].predict_proba(vec[c["feat"]][None])[0]
                for c, w in zip(self.bundle["components"], self.bundle["weights"]))
        order = np.argsort(-P)
        out.update(ok=True, shape=self.classes[order[0]], confidence=float(P[order[0]]),
                   probs={c: float(p) for c, p in zip(self.classes, P)},
                   top2=[(self.classes[i], float(P[i])) for i in order[:2]],
                   ambiguous=bool(P[order[0]] - P[order[1]] < self.bundle.get("ambiguous_margin", 0.10)))
        return out

    def predict_path(self, path, **kw):
        img = F.imread(path)
        return self.predict_bgr(img, **kw)
