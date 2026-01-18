# 🧠 Handwriting Recognition ML Backend

A complete machine learning pipeline for training robust handwriting character recognition models from single user samples.

## 🎯 Overview

This backend takes **ONE handwriting sample per character** from a user and:

1. **Generates hundreds of augmented variations** using handwriting-specific transformations
2. **Trains a robust CNN model** that generalizes well to real handwriting
3. **Provides inference tools** for recognition

The key innovation is using **aggressive but realistic augmentation** to simulate natural handwriting variations, making the model robust despite limited training data.

---

## 📁 Directory Structure

```
backend/
├── README.md               # This file
├── requirements.txt        # Python dependencies
├── setup.py                # Package installation
│
├── src/                    # Source code
│   ├── __init__.py         # Package exports
│   ├── augmentation.py     # Handwriting-specific augmentation
│   ├── dataset_generator.py # Generate augmented datasets
│   ├── data_loader.py      # Efficient data loading
│   ├── model.py            # CNN architectures
│   ├── train.py            # Training pipeline
│   ├── inference.py        # Prediction module
│   └── config.py           # Configuration management
│
├── notebooks/              # Jupyter notebooks
│   └── training.ipynb      # Interactive training
│
├── data/                   # Data storage
│   ├── raw/                # Original user samples
│   │   └── {UserName}/     # One folder per user
│   │       ├── a/          # One folder per character
│   │       │   └── a.png   # Original sample
│   │       ├── b/
│   │       └── ...
│   ├── processed/          # Generated datasets
│   │   └── {dataset_name}/
│   │       ├── train/
│   │       ├── val/
│   │       ├── test/
│   │       └── metadata.json
│   └── splits/             # (Optional) Custom splits
│
├── models/                 # Saved models
│   └── checkpoints/        # Training checkpoints
│
├── configs/                # Configuration files
│   └── training_config.yaml
│
└── logs/                   # Training logs
    └── tensorboard/
```

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# or: venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Prepare Raw Samples

Place your handwriting samples in `data/raw/{YourName}/`:

```
data/raw/JohnDoe/
├── a/
│   └── a.png
├── b/
│   └── b.png
├── 0/
│   └── 0.png
└── ...
```

Each folder contains ONE image of that character.

### 3. Generate Augmented Dataset

```bash
cd src

# Generate 200 samples per character (recommended for training)
python dataset_generator.py \
    --source ../data/raw/JohnDoe \
    --output ../data/processed/johndoe_dataset \
    --samples 200

# Quick test with fewer samples
python dataset_generator.py \
    --source ../data/raw/JohnDoe \
    --output ../data/processed/johndoe_test \
    --samples 20
```

This creates a dataset with train/val/test splits:
- 200 samples × 62 characters = **12,400 training images**
- Split: 70% train, 15% val, 15% test

### 4. Train the Model

```bash
python train.py \
    --dataset ../data/processed/johndoe_dataset \
    --output ../models/johndoe_model \
    --epochs 50 \
    --model handwriting

# Quick training for testing
python train.py \
    --dataset ../data/processed/johndoe_test \
    --output ../models/test_model \
    --epochs 10 \
    --model simple
```

### 5. Run Inference

```bash
python inference.py \
    --model ../models/johndoe_model/best_model.keras \
    --image path/to/handwritten_char.png
```

---

## 🔬 Data Augmentation

The augmentation pipeline is specifically designed for handwriting. Each transformation simulates natural variations in how people write:

### Geometric Transformations

| Transform | Purpose | Range |
|-----------|---------|-------|
| **Rotation** | Writing angle variations | ±15° |
| **Shearing** | Slant/italic style | ±0.2 |
| **Scaling** | Size variations | 0.85-1.15× |
| **Translation** | Position shifts | ±10% |
| **Perspective** | Viewing angle | ±10% |

### Elastic Deformation (Key!)

The most important augmentation for handwriting. Simulates natural stroke variations by applying smooth, random deformations. Based on [Simard et al. 2003](https://citeseerx.ist.psu.edu/viewdoc/download?doi=10.1.1.160.8494&rep=rep1&type=pdf).

```python
from augmentation import elastic_transform

# Apply elastic deformation
deformed = elastic_transform(image, alpha=25, sigma=4)
```

### Stroke Thickness

| Transform | Purpose |
|-----------|---------|
| **Erosion** | Thinner strokes (light pressure) |
| **Dilation** | Thicker strokes (heavy pressure) |

### Noise & Quality

| Transform | Purpose |
|-----------|---------|
| **Gaussian noise** | Paper texture/scan noise |
| **Salt & pepper** | Dust/defects |
| **Blur** | Focus variations |
| **Brightness** | Lighting changes |
| **Contrast** | Ink density |

### ⚠️ What We DON'T Do

- **No horizontal flips** — Would change 'b' to 'd', '6' to '9', etc.
- **No vertical flips** — Would make characters unreadable
- **No extreme rotations** — Beyond ±15° looks unnatural

### Augmentation Example

```python
from augmentation import HandwritingAugmenter

# Create augmenter with custom settings
augmenter = HandwritingAugmenter(
    target_size=(64, 64),
    rotation_range=(-15, 15),
    p_elastic=0.6,  # 60% chance of elastic deformation
    p_thickness=0.4  # 40% chance of stroke thickness change
)

# Generate 200 variations from one image
samples = augmenter.generate_samples(original_image, num_samples=200)
```

---

## 🏗️ Model Architectures

Three CNN architectures are available:

### SimpleNet (~50K params)

Fast training, good for testing:

```
Input(64,64,1) → Conv(32) → Pool → Conv(64) → Pool → Dense(128) → Output
```

### HandwritingNet (~200K params) ⭐ Recommended

Balanced performance and size:

```
Input(64,64,1) 
  → [Conv(32) → Conv(32) → Pool → Dropout]
  → [Conv(64) → Conv(64) → Pool → Dropout]  
  → [Conv(128) → Conv(128) → Pool → Dropout]
  → GlobalAvgPool → Dense(256) → Output
```

Features:
- Batch normalization for stable training
- Progressive dropout (increases through layers)
- L2 regularization
- Global average pooling (fewer parameters)

### ResidualNet (~500K params)

For complex character sets or larger datasets:

```
Input(64,64,1)
  → Conv(32) → ResBlock(32) → Pool
  → ResBlock(64) → ResBlock(64) → Pool
  → ResBlock(128) → ResBlock(128) → Pool
  → GlobalAvgPool → Dense(256) → Output
```

### Model Comparison

| Model | Params | Train Time | Use Case |
|-------|--------|------------|----------|
| SimpleNet | ~50K | Fast | Testing, small datasets |
| HandwritingNet | ~200K | Medium | **Most use cases** |
| ResidualNet | ~500K | Slow | Large datasets, 100+ classes |

---

## 📊 Training Details

### Training Pipeline

```
┌─────────────────┐
│  Raw Samples    │  (1 image per character)
│  data/raw/User/ │
└────────┬────────┘
         │ dataset_generator.py
         ▼
┌─────────────────┐
│ Augmented Data  │  (200+ images per character)
│ data/processed/ │
│ ├── train/      │
│ ├── val/        │
│ └── test/       │
└────────┬────────┘
         │ train.py
         ▼
┌─────────────────┐
│  Trained Model  │
│  models/*.keras │
└────────┬────────┘
         │ inference.py
         ▼
┌─────────────────┐
│   Predictions   │
└─────────────────┘
```

### Training Features

- **Early stopping** — Stops when validation loss stops improving
- **Learning rate reduction** — Reduces LR on plateau
- **Model checkpointing** — Saves best model automatically
- **TensorBoard logging** — Visualize training progress
- **Class weighting** — Handles imbalanced classes
- **Label smoothing** — Reduces overconfidence

### Recommended Settings

| Dataset Size | Samples/Char | Epochs | Model |
|--------------|--------------|--------|-------|
| Quick test | 20 | 10 | simple |
| Standard | 200 | 50 | handwriting |
| Production | 500 | 100 | residual |

---

## 🎯 Supported Characters

Default: 62 classes

| Category | Count | Characters |
|----------|-------|------------|
| Lowercase | 26 | a b c d e f g h i j k l m n o p q r s t u v w x y z |
| Digits | 10 | 0 1 2 3 4 5 6 7 8 9 |
| Special | 26 | ! " # $ @ % * / + - . : ; ? < > = ^ ( ) [ ] { } \ , |

Custom character sets can be used by organizing raw samples accordingly.

---

## 📝 API Reference

### Dataset Generator

```python
from dataset_generator import generate_dataset

stats = generate_dataset(
    source_dir='data/raw/UserName',
    output_dir='data/processed/dataset',
    samples_per_char=200,    # Augmented samples per character
    target_size=(64, 64),    # Image size
    train_split=0.7,         # Training fraction
    val_split=0.15,          # Validation fraction
    test_split=0.15,         # Test fraction
)
```

### Model Training

```python
from train import train

results = train(
    dataset_dir='data/processed/dataset',
    output_dir='models/my_model',
    model_name='handwriting',  # 'simple', 'handwriting', 'residual'
    epochs=50,
    batch_size=32,
    learning_rate=1e-3,
)
```

### Inference

```python
from inference import HandwritingRecognizer

# Load model
recognizer = HandwritingRecognizer('models/my_model/best_model.keras')

# Single prediction
char = recognizer.predict('image.png')

# With confidence
results = recognizer.predict_with_confidence('image.png', top_k=5)
for label, confidence in results:
    print(f"{label}: {confidence:.2%}")

# Batch prediction
chars = recognizer.predict_batch([img1, img2, img3])
```

---

## 📈 Expected Performance

With 200 augmented samples per character (12,400 total images):

| Metric | Expected |
|--------|----------|
| Training Accuracy | 95-99% |
| Validation Accuracy | 90-95% |
| Test Accuracy | 85-92% |
| Top-3 Accuracy | 95-98% |
| Top-5 Accuracy | 97-99% |

Performance improves with:
- More samples per character
- Larger models (ResidualNet)
- More training epochs
- Cleaner original samples

---

## 🔧 Configuration

### YAML Configuration

```yaml
# configs/training_config.yaml
dataset:
  samples_per_char: 200
  train_split: 0.7
  val_split: 0.15
  test_split: 0.15
  image:
    target_size: [64, 64]
    grayscale: true
  augmentation:
    rotation_range: [-15, 15]
    p_elastic: 0.6

training:
  epochs: 50
  batch_size: 32
  learning_rate: 0.001
  model:
    architecture: handwriting
    dropout_rate: 0.4
```

### Programmatic Configuration

```python
from config import Config, get_default_config

config = get_default_config()
config.dataset.samples_per_char = 500
config.training.epochs = 100
config.training.model.architecture = 'residual'
```

---

## 🖥️ Command Line Interface

### Generate Dataset

```bash
python -m src.dataset_generator \
    --source data/raw/UserName \
    --output data/processed/dataset \
    --samples 200 \
    --size 64 \
    --train-split 0.7
```

### Train Model

```bash
python -m src.train \
    --dataset data/processed/dataset \
    --output models/my_model \
    --model handwriting \
    --epochs 50 \
    --batch-size 32 \
    --learning-rate 0.001
```

### Run Inference

```bash
python -m src.inference \
    --model models/my_model/best_model.keras \
    --image path/to/image.png \
    --top-k 5
```

### Verify Dataset

```bash
python -m src.data_loader --dataset data/processed/dataset --verify
```

---

## 📊 TensorBoard

Monitor training with TensorBoard:

```bash
tensorboard --logdir models/my_model/tensorboard
```

Then open http://localhost:6006 in your browser.

---

## 🐛 Troubleshooting

### Out of Memory (OOM)

```python
# Reduce batch size
python train.py --batch-size 16

# Use simpler model
python train.py --model simple
```

### Poor Accuracy

1. **Check original samples** — Are they clean and centered?
2. **Increase augmentation** — More samples per character
3. **Train longer** — More epochs
4. **Use larger model** — Try ResidualNet

### Overfitting

1. **Increase dropout** — `--dropout 0.5`
2. **Add more augmentation** — Increase samples per character
3. **Use early stopping** — Already enabled by default
4. **Reduce model size** — Try SimpleNet

---

## 📚 References

- Simard, P. Y., Steinkraus, D., & Platt, J. C. (2003). Best practices for convolutional neural networks applied to visual document analysis.
- LeCun, Y., et al. (1998). Gradient-based learning applied to document recognition.

---

## 📄 License

This project was created for educational purposes as part of the Romanian Baccalaureate examination (Atestat Informatică).
