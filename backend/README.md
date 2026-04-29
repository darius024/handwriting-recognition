# Backend — Handwriting Recognition ML Engine

Python-based machine learning backend that handles both **handwriting recognition** (image → text) and **handwriting generation** (text → image). Built with Flask and TensorFlow.

## Architecture

```
backend/
├── src/
│   ├── api.py                 # Flask REST API (all endpoints)
│   ├── model.py               # CNN architectures (Simple, Handwriting, Residual)
│   ├── train.py               # Complete training pipeline with callbacks
│   ├── inference.py           # Character recognition engine
│   ├── text_to_handwriting.py # Handwriting image generation
│   ├── augmentation.py        # Data augmentation transforms
│   ├── dataset_generator.py   # Synthetic dataset creation from samples
│   ├── data_loader.py         # Dataset loading and preprocessing
│   ├── config.py              # Configuration management
│   ├── labels.py              # Canonical character ↔ folder/label codec
│   ├── utils.py               # Utility functions
│   └── logging_config.py      # Logging setup
├── data/
│   ├── raw/                   # Original user samples (1 per character)
│   │   └── {username}/        # Each user has a directory
│   │       ├── a/             # Character directories
│   │       ├── b/
│   │       └── ...
│   ├── processed/             # Augmented training datasets
│   │   └── {username}_dataset/
│   └── splits/                # Train/val/test split info
├── models/                    # Trained model storage
│   └── {username}_model/
│       ├── best_model.keras   # Best model by validation accuracy
│       ├── labels.json        # Character → index mapping
│       └── training_config.json
├── configs/
│   └── training_config.yaml   # Default training configuration
├── tests/                     # Pytest test suite
├── logs/                      # Application logs
├── pyproject.toml             # PEP 621 packaging metadata
├── requirements.txt
├── run_server.py              # API server launcher
├── start_server.sh            # Unix start script
└── start_server.bat           # Windows start script
```

## Installation

```bash
# Navigate to backend directory
cd backend

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate      # Linux/macOS
# venv\Scripts\activate       # Windows

# Install dependencies
pip install -r requirements.txt

# Or install as an editable package (for development) using pyproject.toml
pip install -e .
```

### GPU Support (Optional but Recommended)

For GPU-accelerated training, install CUDA-enabled TensorFlow:

```bash
pip install tensorflow[and-cuda]
```

## Running the API Server

### Quick Start

```bash
python run_server.py
```

### With Options

```bash
python run_server.py --host 127.0.0.1 --port 5000 --debug
```

The server now binds to `127.0.0.1` (loopback) by default. Pass an
explicit `--host 0.0.0.0` only when you understand the consequences of
exposing the API on every interface.

### Security-Relevant Environment Variables

| Variable                       | Default                                                     | Purpose                                                                                       |
| ------------------------------ | ----------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| `HANDWRITING_CORS_ORIGINS`     | comma-separated list of localhost variants                  | Allow-list of origins permitted by CORS. Set to `*` to disable the allow-list (not advised).  |
| `HANDWRITING_MAX_IMAGE_BYTES`  | `10485760` (10 MiB)                                         | Hard cap on the size of an inbound base64-decoded image. Oversized payloads return HTTP 400.  |


### Using Convenience Scripts

```bash
./start_server.sh      # Linux/macOS
start_server.bat       # Windows
```

The server will be available at `http://localhost:5000`.

---

## Command-Line Tools

All modules can be run standalone from the command line:

### 1. Generate Augmented Dataset

Creates ~200 augmented samples per character from a single original sample.

```bash
python -m src.dataset_generator \
    --source data/raw/UserName \
    --output data/processed/UserName_dataset \
    --samples-per-char 200
```

### 2. Train Model

Trains a CNN on the augmented dataset.

```bash
python -m src.train \
    --dataset data/processed/UserName_dataset \
    --output models/UserName_model \
    --epochs 50 \
    --model handwriting \
    --batch-size 32
```

### 3. Run Inference

Predict characters from an image.

```bash
python -m src.inference \
    --model models/UserName_model/best_model.keras \
    --image path/to/handwriting.png
```

### 4. Generate Handwriting

Convert text to a handwritten image.

```bash
python -m src.text_to_handwriting \
    "Hello World!" \
    --username UserName \
    --output handwritten.png \
    --height 64 \
    --variation 0.1
```

---

## API Reference

### Server Health

```http
GET /api/health
```

Response:
```json
{
  "status": "healthy",
  "service": "Handwriting Recognition API",
  "version": "2.1.0"
}
```

### User Management

**List Users with Samples:**
```http
GET /api/users
```

**List Trained Models:**
```http
GET /api/models
```

### Sample Upload

Upload base64-encoded handwriting samples:

```http
POST /api/samples/upload
Content-Type: application/json

{
  "username": "John",
  "samples": {
    "a": "<base64_png>",
    "b": "<base64_png>",
    "exclamation": "<base64_png>"
  }
}
```

### Training

**Start Training:**
```http
POST /api/train
Content-Type: application/json

{
  "username": "John",
  "samples_per_char": 200,
  "epochs": 50
}
```

**Check Training Status:**
```http
GET /api/train/status/{username}
```

Response:
```json
{
  "username": "John",
  "status": "training",
  "progress": 65,
  "message": "Training model on 14000 samples..."
}
```

### Recognition (Handwriting → Text)

**Single Character:**
```http
POST /api/predict
Content-Type: application/json

{
  "username": "John",
  "image": "<base64_png>"
}
```

**Multi-Character Text:**
```http
POST /api/predict/text
Content-Type: application/json

{
  "username": "John",
  "image": "<base64_png>"
}
```

### Generation (Text → Handwriting)

```http
POST /api/generate
Content-Type: application/json

{
  "username": "John",
  "text": "Hello World!\nNew line here.",
  "char_height": 64,
  "line_spacing": 1.5,
  "variation": 0.15
}
```

Response:
```json
{
  "success": true,
  "image": "<base64_png>",
  "width": 856,
  "height": 180,
  "available_chars": ["a", "b", "c", "..."]
}
```

---

## CNN Model Architectures

| Architecture | Layers | Parameters | Training Time | Accuracy | Best For |
|-------------|--------|------------|---------------|----------|----------|
| `simple` | 2 conv | ~50K | ~5 min | ~92% | Quick testing |
| `handwriting` | 6 conv (3 blocks of 2) | ~200K | ~15 min | ~96% | **Recommended** |
| `residual` | residual blocks | ~500K | ~30 min | ~98% | Maximum accuracy |

### HandwritingNet Architecture (Default)

```
Input (64x64x1)
    ↓
Conv2D(32) → BN → ReLU → Conv2D(32) → BN → ReLU → MaxPool(2x2)
    ↓
Conv2D(64) → BN → ReLU → Conv2D(64) → BN → ReLU → MaxPool(2x2)
    ↓
Conv2D(128) → BN → ReLU → Conv2D(128) → BN → ReLU → MaxPool(2x2)
    ↓
Flatten → Dense(256) → Dropout(0.4) → ReLU
    ↓
Dense(128) → Dropout(0.4) → ReLU
    ↓
Dense(num_classes) → Softmax
```

---

## Data Augmentation Pipeline

Each original sample is transformed into ~200 variations using:

| Transform | Range | Purpose |
|-----------|-------|---------|
| Rotation | ±15° | Simulate writing angle variation |
| Scaling | 85-115% | Handle different character sizes |
| Shearing | ±0.2 | Slant variation |
| Translation | ±10% | Position variation |
| Elastic Deformation | α=25, σ=4 | Natural handwriting distortion |
| Stroke Thickness | ±1px | Pen pressure variation |
| Gaussian Noise | σ=0.02 | Sensor noise simulation |
| Blur | 0-1px | Focus variation |
| Brightness | ±20% | Lighting conditions |
| Contrast | ±20% | Paper/ink quality |

---

## Configuration

### Training Configuration (`configs/training_config.yaml`)

```yaml
dataset:
  samples_per_char: 200
  train_split: 0.7
  val_split: 0.15
  test_split: 0.15
  image:
    target_size: [64, 64]
    grayscale: true
    normalize: true

training:
  epochs: 50
  batch_size: 32
  learning_rate: 0.001
  optimizer: adam
  label_smoothing: 0.1
  patience_early_stop: 15
  patience_reduce_lr: 5
  min_lr: 0.000001
  use_class_weights: true

augmentation:
  rotation_range: [-15, 15]
  shear_range: [-0.2, 0.2]
  scale_range: [0.85, 1.15]
  translate_range: [-0.1, 0.1]
  elastic_alpha: 25
  elastic_sigma: 4
```

---

## Testing

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_model.py -v
```

---

## Performance Optimization

### GPU Training

TensorFlow auto-detects available GPUs. To verify:

```python
import tensorflow as tf
print(tf.config.list_physical_devices('GPU'))
```

### Memory Management

For limited GPU memory, enable memory growth:

```python
gpus = tf.config.experimental.list_physical_devices('GPU')
for gpu in gpus:
    tf.config.experimental.set_memory_growth(gpu, True)
```

### Batch Size Recommendations

| GPU Memory | Batch Size |
|-----------|------------|
| 4 GB | 16 |
| 8 GB | 32 (default) |
| 16 GB+ | 64-128 |

---

## Troubleshooting

### Common Issues

**"No module named src"**
```bash
pip install -e .  # Install as editable package
```

**"CUDA out of memory"**
- Reduce batch size in training config
- Enable memory growth (see above)

**"No samples found for user"**
- Ensure samples exist in `data/raw/{username}/`
- Check folder names match character labels

**Training accuracy stuck at low value**
- Increase `samples_per_char` (try 500)
- Check image quality of original samples
- Ensure enough character variation in samples
