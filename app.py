import os
import io
import numpy as np
from flask import Flask, request, jsonify, render_template, send_from_directory
from PIL import Image

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max

# ─── Classes & configuration des poubelles ───────────────────────────────────
CLASS_INFO = {
    "carton": {
        "label": "Carton",
        "emoji": "📦",
        "bin_color": "#8B4513",
        "bin_label": "Poubelle Marron",
        "bin_icon": "🟤",
        "description": "Boîtes, emballages en carton, papier d'emballage ondulé.",
        "tips": "Aplatissez les boîtes pour économiser de la place.",
    },
    "verre": {
        "label": "Verre",
        "emoji": "🍾",
        "bin_color": "#228B22",
        "bin_label": "Poubelle Verte",
        "bin_icon": "🟢",
        "description": "Bouteilles, bocaux, flacons en verre.",
        "tips": "Retirez les bouchons et couvercles avant de jeter.",
    },
    "metal": {
        "label": "Métal",
        "emoji": "🥫",
        "bin_color": "#FFD700",
        "bin_label": "Poubelle Jaune",
        "bin_icon": "🟡",
        "description": "Canettes, boîtes de conserve, aérosols, barquettes aluminium.",
        "tips": "Rincez légèrement les boîtes avant de les recycler.",
    },
    "papier": {
        "label": "Papier",
        "emoji": "📄",
        "bin_color": "#4169E1",
        "bin_label": "Poubelle Bleue",
        "bin_icon": "🔵",
        "description": "Journaux, magazines, feuilles, enveloppes.",
        "tips": "Évitez les papiers souillés ou huileux.",
    },
    "plastique": {
        "label": "Plastique",
        "emoji": "🧴",
        "bin_color": "#FFD700",
        "bin_label": "Poubelle Jaune",
        "bin_icon": "🟡",
        "description": "Bouteilles, flacons, barquettes, emballages plastique.",
        "tips": "Vérifiez le symbole de recyclage sur l'emballage.",
    },
    "autre": {
        "label": "Autre / Résiduel",
        "emoji": "🗑️",
        "bin_color": "#696969",
        "bin_label": "Poubelle Grise",
        "bin_icon": "⚫",
        "description": "Déchets non recyclables, emballages mixtes.",
        "tips": "Pensez à réduire vos déchets non recyclables.",
    },
}

CLASS_NAMES = ["carton", "verre", "metal", "papier", "plastique", "autre"]
MODEL_PATH = os.path.join(os.path.dirname(__file__), "model_tri_dechets.h5")
model = None


def load_model():
    """Charge le modèle Keras/TensorFlow (essaie plusieurs variantes)."""
    global model

    if not os.path.exists(MODEL_PATH):
        print(f"[SmartBin] ⚠️  Fichier modèle introuvable : {MODEL_PATH}")
        return

    loaders = []
    # Variante 1 : tensorflow standard
    try:
        from tensorflow.keras.models import load_model as _l
        loaders.append(("tensorflow.keras", _l))
    except ImportError:
        pass
    # Variante 2 : keras standalone (tensorflow >= 2.16 ou keras 3)
    try:
        from keras.models import load_model as _l
        loaders.append(("keras", _l))
    except ImportError:
        pass
    # Variante 3 : tf.keras via l'API tf directe
    try:
        import tensorflow as tf
        loaders.append(("tf.keras", tf.keras.models.load_model))
    except ImportError:
        pass

    if not loaders:
        print("[SmartBin] ⚠️  TensorFlow/Keras non installé — mode démo activé.")
        print("[SmartBin]    → Installez-le : pip install tensorflow-cpu")
        return

    for name, loader in loaders:
        try:
            model = loader(MODEL_PATH)
            print(f"[SmartBin] ✅ Modèle chargé via {name}")
            return
        except Exception as e:
            print(f"[SmartBin] ⚠️  Échec via {name} : {e}")

    print("[SmartBin] ❌ Impossible de charger le modèle — mode démo activé.")
    model = None


def preprocess_image(image_bytes):
    """Prépare l'image pour MobileNetV2 (224×224, normalisée)."""
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img = img.resize((224, 224), Image.LANCZOS)
    arr = np.array(img, dtype=np.float32) / 255.0
    return np.expand_dims(arr, axis=0)


def predict(image_bytes):
    """Effectue la prédiction sur une image."""
    if model is None:
        raise RuntimeError("Modèle non chargé.")
    x = preprocess_image(image_bytes)
    preds = model.predict(x, verbose=0)[0]
    idx = int(np.argmax(preds))
    confidence = float(preds[idx]) * 100

    # Top-3 résultats
    top3_idx = np.argsort(preds)[::-1][:3]
    top3 = [
        {"class": CLASS_NAMES[i], "label": CLASS_INFO[CLASS_NAMES[i]]["label"], "confidence": round(float(preds[i]) * 100, 1)}
        for i in top3_idx
    ]

    return CLASS_NAMES[idx], confidence, top3


# ─── Routes ──────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict_route():
    if "image" not in request.files:
        return jsonify({"error": "Aucune image reçue."}), 400

    file = request.files["image"]
    if file.filename == "":
        return jsonify({"error": "Fichier vide."}), 400

    allowed = {"jpg", "jpeg", "png", "webp", "gif", "bmp"}
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in allowed:
        return jsonify({"error": f"Format non supporté: {ext}"}), 400

    image_bytes = file.read()

    if model is None:
        # Mode démo si le modèle n'est pas disponible
        import random
        cls = random.choice(CLASS_NAMES)
        confidence = round(random.uniform(70, 95), 1)
        info = CLASS_INFO[cls]
        return jsonify({
            "demo": True,
            "class": cls,
            "confidence": confidence,
            "bin_label": info["bin_label"],
            "bin_color": info["bin_color"],
            "bin_icon": info["bin_icon"],
            "label": info["label"],
            "emoji": info["emoji"],
            "description": info["description"],
            "tips": info["tips"],
            "top3": [{"class": cls, "label": info["label"], "confidence": confidence}],
        })

    cls, confidence, top3 = predict(image_bytes)
    info = CLASS_INFO[cls]

    return jsonify({
        "demo": False,
        "class": cls,
        "confidence": round(confidence, 1),
        "bin_label": info["bin_label"],
        "bin_color": info["bin_color"],
        "bin_icon": info["bin_icon"],
        "label": info["label"],
        "emoji": info["emoji"],
        "description": info["description"],
        "tips": info["tips"],
        "top3": top3,
    })


@app.route("/health")
def health():
    return jsonify({"status": "ok", "model_loaded": model is not None})


if __name__ == "__main__":
    load_model()
    port = int(os.environ.get("PORT", 5000))
    print(f"[SmartBin] 🚀 Serveur démarré sur http://localhost:{port}")
    app.run(host="0.0.0.0", port=port, debug=False)
