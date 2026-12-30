import os
import tempfile
import uuid
from pathlib import Path

import cv2
import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request
from werkzeug.utils import secure_filename

BASE = Path(__file__).resolve().parent
MODELS = BASE / "models"
MODEL_PATH = MODELS / "trend_model.joblib"
METRICS_PATH = MODELS / "metrics.joblib"
ALLOWED = {"mp4", "mov", "avi", "mkv", "webm"}


def load_metrics():
    """Load metrics safely and normalize numeric values."""
    if not METRICS_PATH.exists():
        return None
    try:
        raw = joblib.load(METRICS_PATH)
        if not isinstance(raw, dict):
            return None
        result = {}
        for key in ("accuracy", "precision", "recall", "f1"):
            value = raw.get(key)
            result[key] = float(value) if value is not None else None
        result["samples"] = int(raw.get("samples", 0))
        return result
    except Exception:
        return None


def load_model():
    return joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None


def video_meta(path):
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise ValueError("تعذر قراءة ملف الفيديو. جرّب فيديو بصيغة MP4 أو MOV.")
    try:
        fps = float(cap.get(cv2.CAP_PROP_FPS) or 0)
        frames = float(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
        return {
            "duration_seconds": round(frames / fps, 2) if fps else 0,
            "width": width,
            "height": height,
            "fps": round(fps, 2),
        }
    finally:
        cap.release()


def create_app():
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = int(os.getenv("MAX_UPLOAD_MB", "100")) * 1024 * 1024

    @app.after_request
    def headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response

    @app.errorhandler(413)
    def too_large(_):
        return jsonify(error="حجم الفيديو أكبر من الحد المسموح."), 413

    @app.route("/")
    def home():
        return render_template("index.html")

    @app.route("/api/health")
    def health():
        model = load_model()
        metrics = load_metrics()
        return jsonify({
            "status": "ok",
            "model_loaded": model is not None,
            "metrics_available": metrics is not None,
            "metrics": metrics,
        })

    @app.route("/api/predict", methods=["POST"])
    def predict():
        model = load_model()
        metrics = load_metrics()

        if model is None:
            return jsonify(error="النموذج غير موجود. ضع البيانات داخل data ثم شغّل: python train_model.py"), 503

        video = request.files.get("video")
        if not video or not video.filename:
            return jsonify(error="ارفع فيديو أولاً."), 400

        filename = secure_filename(video.filename)
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        if ext not in ALLOWED:
            return jsonify(error="صيغة الفيديو غير مدعومة. استخدم MP4 أو MOV أو AVI أو MKV أو WEBM."), 400

        path = Path(tempfile.gettempdir()) / f"mgtrend_{uuid.uuid4().hex}.{ext}"
        video.save(path)

        try:
            meta = video_meta(str(path))
            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip()
            tags = request.form.get("tags", "").strip()

            row = pd.DataFrame([{
                "category_id": float(request.form.get("category_id", 24)),
                "publish_hour": float(request.form.get("publish_hour", 18)),
                "publish_day": float(request.form.get("publish_day", 0)),
                "trending_month": float(request.form.get("trending_month", 1)),
                "title_length": len(title),
                "description_length": len(description),
                "tags_count": 0 if not tags else len([x for x in tags.replace("|", ",").split(",") if x.strip()]),
                "country": request.form.get("country", "US"),
            }])

            probability = float(model.predict_proba(row)[0][1])
            prediction = int(model.predict(row)[0])

            return jsonify({
                "prediction": prediction,
                "label": "مرشح قوي للترند" if prediction else "احتمال الترند يحتاج تحسين",
                "probability": round(probability * 100, 2),
                "confidence": "مرتفع" if probability >= .70 else ("متوسط" if probability >= .45 else "منخفض"),
                "video": meta,
                "metrics": metrics,
                "note": "النتيجة تقدير احتمالي مبني على بيانات التدريب وليست ضمانًا لنجاح الفيديو.",
            })
        except Exception:
            app.logger.exception("Prediction failed")
            return jsonify(error="تعذر تنفيذ التحليل. تأكد من الفيديو والبيانات المدخلة."), 500
        finally:
            try:
                path.unlink(missing_ok=True)
            except OSError:
                pass

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
