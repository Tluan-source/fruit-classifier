from flask import Flask, render_template, request, make_response
import os
import cv2
import numpy as np
import joblib
import time
import random
from skimage.feature import graycomatrix, graycoprops, hog, local_binary_pattern
import warnings

# Tắt warnings
warnings.filterwarnings('ignore', category=UserWarning)
warnings.filterwarnings('ignore', category=FutureWarning)
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'  # Tắt TensorFlow warnings nếu có

# ================== FLASK INIT ==================
app = Flask(__name__)
UPLOAD_FOLDER = "static/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ================== CONFIG ==================
TARGET_SIZE_SVM = (128, 104)
TARGET_SIZE_KNN = (64, 64)

MODEL_ACCURACIES = {
    "svm": 76.0,
    "knn": 78.0,
    "rf": 82.0,
    "softmax": 57.0,
    "ensemble": 91.0
}

# ================== LOAD MODELS ==================
MODELS = {
    "svm": {
        "model": joblib.load("SVM/svm_model_fruit.pkl"),
        "scaler": joblib.load("SVM/svm_scaler_fruit.pkl"),
        "pca": joblib.load("SVM/svm_pca_fruit.pkl"),
        "labels": joblib.load("SVM/svm_categories_fruit.pkl")
    },
    "knn": {
        "model": joblib.load("KNN/knn_model_fruit.pkl"),
        "scaler": joblib.load("KNN/knn_scaler_fruit.pkl"),
        "pca": joblib.load("KNN/knn_pca_fruit.pkl"),
        "labels": joblib.load("KNN/knn_categories_fruit.pkl")
    },
    "rf": {
        "model": joblib.load("RandomForest/model_rf_82.pkl"),
        "scaler": joblib.load("RandomForest/rf_scaler_fruit.pkl"),
        "pca": joblib.load("RandomForest/rf_pca_fruit.pkl"),
        "labels": joblib.load("RandomForest/rf_categories_fruit.pkl")
    },
    "softmax": {
        "model": joblib.load("Softmax/lr_softmax_fruits_model.pkl"),
        "scaler": joblib.load("Softmax/lr_scaler_fruits.pkl"),
        "pca": joblib.load("Softmax/lr_pca_fruits.pkl"),
        "labels": joblib.load("Softmax/lr_categories_fruits.pkl")
    }
}

ENSEMBLE_WEIGHTS = {
    "rf": 3.5,
    "knn": 2,
    "svm": 3,
    "softmax": 0.8
}

def extract_features_svm(img_path):
    img = cv2.imread(img_path)
    if img is None:
        raise ValueError(f"Cannot read image: {img_path}")
    img = cv2.resize(img, TARGET_SIZE_SVM)
    img = cv2.GaussianBlur(img, (3, 3), sigmaX=0.5)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    hist = cv2.calcHist([hsv], [0, 1, 2], None, [8, 8, 8], [0, 180, 0, 256, 0, 256])
    hist = cv2.normalize(hist, hist).flatten()

    levels = 32
    quant = (gray * (levels - 1) / 255).astype(np.uint8)
    glcm = graycomatrix(quant, [1], [0, np.pi/4, np.pi/2, 3*np.pi/4],
                        levels=levels, symmetric=True, normed=True)

    glcm_feats = [graycoprops(glcm, p).mean()
                  for p in ["contrast", "dissimilarity", "homogeneity",
                            "energy", "correlation", "ASM"]]

    P = glcm / (glcm.sum() + 1e-12)
    glcm_feats.append(-np.sum(P * np.log2(P + 1e-12)))

    _, th = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    th = cv2.morphologyEx(th, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8), iterations=1)
    cnts, _ = cv2.findContours(th, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if not cnts:
        shape_feats = np.zeros(8, dtype=np.float32)
    else:
        c = max(cnts, key=cv2.contourArea)
        area = cv2.contourArea(c) + 1e-6
        perimeter = cv2.arcLength(c, True) + 1e-6
        x, y, w, h = cv2.boundingRect(c)
        rect_area = (w * h) + 1e-6
        circularity = 4 * np.pi * area / (perimeter * perimeter)
        extent = area / rect_area
        hull = cv2.convexHull(c)
        hull_area = cv2.contourArea(hull) + 1e-6
        solidity = area / hull_area
        aspect_ratio = w / (h + 1e-6)
        eq_diameter = np.sqrt(4 * area / np.pi)
        bbox_area_ratio = rect_area / (TARGET_SIZE_SVM[0] * TARGET_SIZE_SVM[1] + 1e-6)
        shape_feats = np.array([area, perimeter, circularity, extent, solidity, 
                                aspect_ratio, eq_diameter, bbox_area_ratio], dtype=np.float32)

    return np.hstack([hist, glcm_feats, shape_feats]).reshape(1, -1)


def extract_features_knn(img_path):
    img = cv2.imread(img_path)
    if img is None:
        raise ValueError(f"Cannot read image: {img_path}")
    img = cv2.resize(img, TARGET_SIZE_KNN)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    hist = cv2.calcHist([hsv], [0, 1, 2], None, [16, 16, 16], [0, 180, 0, 256, 0, 256])
    hist = cv2.normalize(hist, hist).flatten()

    hog_feat = hog(
        gray,
        orientations=9,
        pixels_per_cell=(8, 8),
        cells_per_block=(2, 2),
        block_norm="L2-Hys"
    )

    lbp = local_binary_pattern(gray, 24, 3, method="uniform")
    lbp_hist, _ = np.histogram(lbp.ravel(), bins=26, range=(0, 26))
    lbp_hist = lbp_hist.astype(np.float32)
    lbp_hist /= (lbp_hist.sum() + 1e-7)

    return np.hstack([hist, hog_feat, lbp_hist]).reshape(1, -1)


def extract_features_softmax(img_path):
    """Softmax model expects 5165 features: HSV 15x15x15 + HOG + LBP 26"""
    img = cv2.imread(img_path)
    if img is None:
        raise ValueError(f"Cannot read image: {img_path}")
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, TARGET_SIZE_KNN) 
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)

    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
    hist = cv2.calcHist([hsv], [0, 1, 2], None, [15, 15, 15], [0, 180, 0, 256, 0, 256])
    color_feat = cv2.normalize(hist, hist).flatten()

    hog_feat = hog(
        gray,
        orientations=9,
        pixels_per_cell=(8, 8),
        cells_per_block=(2, 2),
        block_norm="L2-Hys"
    )

    lbp = local_binary_pattern(gray, 24, 3, method="uniform")
    lbp_hist, _ = np.histogram(lbp.ravel(), bins=26, range=(0, 26))
    lbp_hist = lbp_hist.astype(np.float32)
    lbp_hist /= (lbp_hist.sum() + 1e-7)

    return np.hstack([color_feat, hog_feat, lbp_hist]).reshape(1, -1)

@app.route("/", methods=["GET", "POST"])
def index():
    result = model_used = img_path = accuracy = probabilities = None
    individual_predictions = None

    if request.method == "POST":
        model_name = request.form["model"]
        file = request.files["image"]

        if file:

            filename = f"{int(time.time()*1000)}_{random.randint(1000,9999)}_{file.filename}"
            img_path = os.path.join(UPLOAD_FOLDER, filename)
            file.save(img_path)

            accuracy = MODEL_ACCURACIES.get(model_name, 0)

            if model_name in ["svm", "knn", "rf", "softmax"]:
                extractor = {
                    "svm": extract_features_svm,
                    "knn": extract_features_knn,
                    "rf": extract_features_knn,
                    "softmax": extract_features_softmax
                }[model_name]

                X = extractor(img_path)
                X = MODELS[model_name]["scaler"].transform(X)
                X = MODELS[model_name]["pca"].transform(X)

                model = MODELS[model_name]["model"]
                labels = MODELS[model_name]["labels"]

                probs = model.predict_proba(X)[0]
                idx = np.argmax(probs)
                result = labels[idx]

                probabilities = {
                    labels[i]: round(probs[i] * 100, 2)
                    for i in range(len(probs))
                }
                probabilities = dict(sorted(probabilities.items(),
                                            key=lambda x: x[1],
                                            reverse=True))

            elif model_name == "ensemble":
                labels = MODELS["rf"]["labels"]

                if isinstance(labels, dict):
                    class_names = sorted(labels.values())
                else: 
                    class_names = sorted(labels)
                
                n_classes = len(class_names)
 
                name_to_idx = {name: i for i, name in enumerate(class_names)}

                weighted_probs = np.zeros(n_classes)
                total_weight = sum(ENSEMBLE_WEIGHTS.values())
                
                individual_predictions = {}

                for model_key in ["rf", "knn", "svm", "softmax"]:

                    if model_key == "svm":
                        X = extract_features_svm(img_path)
                    elif model_key == "softmax":
                        X = extract_features_softmax(img_path)
                    else:
                        X = extract_features_knn(img_path)

                    X = MODELS[model_key]["scaler"].transform(X)
                    X = MODELS[model_key]["pca"].transform(X)

                    model_probs = MODELS[model_key]["model"].predict_proba(X)[0]
                    model_labels = MODELS[model_key]["labels"]

                    if isinstance(model_labels, list):
                        model_labels = {i: name for i, name in enumerate(model_labels)}

                    aligned_probs = np.zeros(n_classes)
                    for model_idx, prob in enumerate(model_probs):
                        class_name = model_labels[model_idx]
                        common_idx = name_to_idx[class_name]
                        aligned_probs[common_idx] = prob

                    top3_indices = np.argsort(model_probs)[-3:][::-1]
                    top3_predictions = []
                    for idx in top3_indices:
                        top3_predictions.append({
                            "class": model_labels[idx],
                            "probability": round(model_probs[idx] * 100, 2)
                        })
                    
                    individual_predictions[model_key.upper()] = {
                        "weight": ENSEMBLE_WEIGHTS[model_key],
                        "top3": top3_predictions
                    }

                    weight = ENSEMBLE_WEIGHTS[model_key]
                    weighted_probs += aligned_probs * weight

                weighted_probs /= total_weight

                idx = np.argmax(weighted_probs)
                result = class_names[idx]

                probabilities = {
                    class_names[i]: round(weighted_probs[i] * 100, 2)
                    for i in range(n_classes)
                }
                probabilities = dict(sorted(probabilities.items(),
                                            key=lambda x: x[1],
                                            reverse=True))

            model_used = model_name.upper()

    if img_path:
        img_path = f"{img_path}?t={int(time.time())}"

    response = make_response(
        render_template(
            "index.html",
            result=result,
            model=model_used,
            image=img_path,
            accuracy=accuracy,
            probabilities=probabilities,
            ensemble_details=individual_predictions
        )
    )

    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

# ================== MAIN ==================
if __name__ == "__main__":
    app.run(debug=True)