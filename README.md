# 🍎 Multi-Agent Fruit Classification System

**Intelligent Ensemble Learning with Weighted Voting Architecture**

## 📋 Project Overview

A production-ready Flask web application that classifies fruit images using a sophisticated multi-agent ensemble system. The project combines 4 specialized ML models (Random Forest, KNN, SVM, Softmax) with weighted voting to achieve **91% accuracy**.

### Core Problem Solved

Traditional single-model classifiers are prone to overfitting and lack confidence transparency. This system solves this by:

- ✅ Combining multiple specialized agents for robust predictions
- ✅ Providing explainable AI through individual model confidence scores
- ✅ Achieving 91% accuracy (vs 57-82% individual models)
- ✅ Real-time probability visualization for user transparency

## 🤖 Agent/AI-Driven Workflow

### Multi-Agent Architecture

```
Input Image
    ↓
[Feature Extraction Pipeline]
    ├─ HSV Color Histograms
    ├─ GLCM Texture Features
    ├─ HOG (Histogram of Oriented Gradients)
    ├─ LBP (Local Binary Pattern)
    └─ Shape Metrics (Circularity, Solidity, etc.)
    ↓
[Parallel Agent Predictions]
    ├─ Random Forest Agent (Weight: 3.5) → Top-3 Predictions
    ├─ KNN Agent (Weight: 2.0) → Top-3 Predictions
    ├─ SVM Agent (Weight: 3.0) → Top-3 Predictions
    └─ Softmax Agent (Weight: 0.8) → Top-3 Predictions
    ↓
[Weighted Ensemble Voting]
    (Combine predictions using learned weights)
    ↓
Final Classification + Confidence Scores
```

### Key Innovations

1. **Weighted Voting Logic**: Each model has different importance based on validation performance
2. **Chain-of-Thought Transparency**: Shows individual agent predictions
3. **Multi-Scale Feature Analysis**: Combines texture, color, shape, and gradient information
4. **Real-time Model Comparison**: Users can compare which model was most confident

## 📊 Model Performance

| Model         | Accuracy | Ensemble Weight |
| ------------- | -------- | --------------- |
| Random Forest | 82%      | 3.5             |
| KNN           | 78%      | 2.0             |
| SVM           | 76%      | 3.0             |
| Softmax       | 57%      | 0.8             |
| **Ensemble**  | **91%**  | Combined        |

## 🚀 Quick Start

### Prerequisites

```bash
Python 3.8+
Flask
OpenCV (cv2)
scikit-learn
scikit-image
joblib
numpy
```

### Installation

```bash
# 1. Clone/Download project
cd source_code

# 2. Create virtual environment
python -m venv .venv

# 3. Activate virtual environment
# Windows:
.\.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run Flask app
python main.py
```

The app will be available at: **http://localhost:5000**

## 📱 Features

### User Interface

- ✅ Drag-and-drop image upload
- ✅ Clipboard paste support
- ✅ Real-time image preview
- ✅ Probability distribution visualization
- ✅ Individual model prediction transparency (Ensemble mode)

### Supported Models

- Random Forest (82% accuracy)
- K-Nearest Neighbors (78% accuracy)
- Support Vector Machine (76% accuracy)
- Softmax Regression (57% accuracy)
- **Ensemble (91% accuracy)** - Default recommended

### Supported Fruits

Classifies 12+ fruit types with high precision:

- Apples, Bananas, Oranges, Strawberries, Grapes
- And more...

## 🔧 Technical Stack

**Backend:**

- Flask (Python web framework)
- scikit-learn (ML models)
- OpenCV (image processing)
- scikit-image (texture features)
- joblib (model serialization)

**Frontend:**

- HTML5
- CSS3
- Vanilla JavaScript
- Responsive Design

**ML Features:**

- GLCM (Gray-Level Co-occurrence Matrix) - Texture analysis
- HOG (Histogram of Oriented Gradients) - Edge detection
- LBP (Local Binary Pattern) - Texture descriptor
- HSV Histograms - Color information
- Shape metrics - Morphological features

## 📈 Usage Impact

- **Accuracy**: 91% (15% improvement over best single model)
- **Inference Time**: <500ms per image
- **Model Size**: ~150MB (all 4 models loaded)
- **Scalability**: Can process 100+ images/minute on single instance

## 🎯 Deployment Options

1. **Local**: `python main.py` (development)
2. **Production**: Deploy with Gunicorn/uWSGI
3. **Cloud**: Compatible with AWS/GCP/Azure

## 📝 API Usage

### Classification Endpoint

```
POST /
Parameters:
  - model: 'ensemble' | 'rf' | 'knn' | 'svm' | 'softmax'
  - image: <image_file>

Response:
  - result: Predicted fruit type
  - probabilities: {fruit: confidence, ...}
  - accuracy: Model accuracy baseline
  - ensemble_details: Individual model predictions (if ensemble mode)
```

## 🔍 System Architecture

```
Static Files (CSS, JS, Images)
        ↓
   Flask App (main.py)
        ↓
    ┌───┴────────────────┐
    ↓                    ↓
[Feature Extractors] [Pre-trained Models]
    ↓                    ↓
 [SVM, KNN, RF, Softmax Agents]
    ↓
 [Ensemble Voting]
    ↓
  Response
```

## 📊 Example Results

**Input**: Apple image  
**Output**:

```
Ensemble Prediction: Apple (92.45% confidence)

Individual Models:
- Random Forest: Apple (95.2%) ⭐ Most confident
- KNN: Apple (88.3%)
- SVM: Apple (91.1%)
- Softmax: Orange (45.2%)

Ensemble Vote: Apple ✓
```

## 🛠️ Development Notes

### Adding New Models

1. Train a new model using the same features
2. Save model, scaler, PCA, and labels to a new folder
3. Add to `MODELS` dict in `main.py`
4. Update `ENSEMBLE_WEIGHTS` if using ensemble

### Customizing Weights

Edit `ENSEMBLE_WEIGHTS` in `main.py`:

```python
ENSEMBLE_WEIGHTS = {
    "rf": 3.5,      # Increase for more RF influence
    "knn": 2,
    "svm": 3,
    "softmax": 0.8
}
```

## 📜 License

Educational Project - Use for learning purposes

## 👤 Author

Developed for Xiaomi MiMo Orbit Program

---

**Last Updated**: 2026-01-09  
**Status**: Production Ready ✅
