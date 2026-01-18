# 🧠 Handwriting Recognition ML Backend

Machine learning backend for the handwriting recognition system. Uses TensorFlow/Keras to train a CNN model for character classification.

## 📁 Directory Structure

```
backend/
├── README.md               # This file
├── requirements.txt        # Python dependencies
│
├── src/                    # Source code modules
│   ├── __init__.py         # Package initialization
│   ├── model.py            # CNN model definition
│   ├── data_loader.py      # Dataset loading utilities
│   ├── augmentation.py     # Data augmentation functions
│   ├── train.py            # Training script
│   ├── inference.py        # Prediction/inference
│   └── utils.py            # Helper functions
│
├── notebooks/              # Jupyter notebooks
│   └── training.ipynb      # Interactive training notebook
│
├── data/                   # Dataset storage
│   ├── raw/                # Original handwriting samples
│   │   └── {ProfileName}/  # Samples organized by user
│   │       └── {char}/     # Character class folders
│   ├── processed/          # Preprocessed data
│   └── splits/             # Train/val/test splits
│
├── models/                 # Trained models
│   └── checkpoints/        # Model checkpoints
│
└── configs/                # Configuration files
    └── training_config.yaml
```

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Create virtual environment
python -m venv venv

# Activate (Linux/macOS)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Prepare Data

Place handwriting samples in `data/raw/` with the following structure:

```
data/raw/
├── a/
│   ├── a_001.png
│   ├── a_002.png
│   └── ...
├── b/
│   ├── b_001.png
│   └── ...
└── ...
```

Each subfolder name is the character class label.

### 3. Train Model

**Using the training script:**

```bash
cd src
python train.py --data-path ../data/raw --epochs 50 --batch-size 32
```

**Using Jupyter notebook:**

```bash
jupyter notebook notebooks/training.ipynb
```

### 4. Run Inference

```python
from src.inference import HandwritingRecognizer

# Load trained model
recognizer = HandwritingRecognizer('models/checkpoints/best_model.keras')

# Predict single character
import cv2
image = cv2.imread('path/to/character.png')
prediction = recognizer.predict_single(image)
print(f"Predicted: {prediction}")

# Predict with confidence
results = recognizer.predict_with_confidence(image, top_k=3)
for char, conf in results:
    print(f"  {char}: {conf:.2%}")
```

## 🏗️ Model Architecture

```
Input (64×64×3 RGB)
    │
    ├─► Conv2D (32 filters, 3×3) + ReLU
    ├─► MaxPooling2D (2×2)
    │
    ├─► Conv2D (64 filters, 3×3) + ReLU
    ├─► MaxPooling2D (2×2)
    │
    ├─► Conv2D (64 filters, 3×3) + ReLU
    ├─► MaxPooling2D (2×2)
    │
    ├─► Flatten
    ├─► Dense (64 units) + ReLU
    │
    └─► Dense (76 units) + Softmax → Output
```

**Total Parameters:** ~208,780

## 📊 Supported Characters (76 Classes)

| Category | Characters |
|----------|------------|
| Lowercase | a-z (26) |
| Uppercase | A-Z (26) |
| Digits | 0-9 (10) |
| Special | `! " # $ @ % * / + - . : ; ? < > = ^ ( ) [ ] { } \` (14) |

## ⚙️ Configuration

Edit `configs/training_config.yaml` to customize:

- Model architecture
- Training hyperparameters
- Data augmentation settings
- Callback configurations

## 🔧 API Server (Future)

A Flask API server for frontend integration is planned:

```bash
python -m flask --app src.api:app run --port 5000
```

Endpoints:
- `POST /predict` - Predict character from image
- `POST /predict-text` - Predict text from line image

## 📝 Module Reference

| Module | Description |
|--------|-------------|
| `model.py` | CNN architecture definition and compilation |
| `data_loader.py` | Load images, create datasets, train/val/test splits |
| `augmentation.py` | Scale, rotate, color transforms, noise injection |
| `train.py` | Complete training pipeline with callbacks |
| `inference.py` | `HandwritingRecognizer` class for predictions |
| `utils.py` | Character/line extraction, visualization helpers |
