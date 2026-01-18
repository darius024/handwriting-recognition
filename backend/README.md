# Handwriting Recognition ML Backend

Python-based machine learning backend for handwriting recognition and generation.

## Architecture

```
backend/
├── src/
│   ├── api.py              # Flask REST API server
│   ├── model.py            # CNN model architectures
│   ├── train.py            # Training pipeline
│   ├── inference.py        # Prediction engine
│   ├── augmentation.py     # Data augmentation
│   ├── dataset_generator.py # Dataset creation
│   ├── text_to_handwriting.py # Generate handwriting
│   ├── data_loader.py      # Data loading utilities
│   ├── config.py           # Configuration
│   ├── utils.py            # Utility functions
│   └── logging_config.py   # Logging setup
├── data/
│   ├── raw/                # Original user samples
│   └── processed/          # Augmented datasets
├── models/                 # Trained models
├── logs/                   # Log files
├── configs/
│   └── training_config.yaml
├── requirements.txt
├── run_server.py           # API server launcher
├── setup.py                # Package setup
├── start_server.sh         # Unix start script
└── start_server.bat        # Windows start script
```

## Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Or install as package
pip install -e .
```

## Usage

### 1. Start API Server

```bash
python run_server.py
# Or use the convenience scripts:
./start_server.sh      # Unix
start_server.bat       # Windows
```

### 2. Generate Dataset from Samples

```bash
python -m src.dataset_generator \
    --source data/raw/UserName \
    --output data/processed/UserName_dataset \
    --samples-per-char 200
```

### 3. Train Model

```bash
python -m src.train \
    --dataset data/processed/UserName_dataset \
    --output models/UserName_model \
    --epochs 50 \
    --model handwriting
```

### 4. Run Inference

```bash
python -m src.inference \
    --model models/UserName_model/best_model.keras \
    --image test_image.png
```

### 5. Generate Handwriting from Text

```bash
python -m src.text_to_handwriting \
    "Hello World!" \
    --username UserName \
    --output handwritten.png
```

## API Reference

### Health Check
```http
GET /api/health
```

### Upload Samples
```http
POST /api/samples/upload
Content-Type: application/json

{
    "username": "John",
    "samples": {
        "a": "<base64_image>",
        "b": "<base64_image>"
    }
}
```

### Start Training
```http
POST /api/train
Content-Type: application/json

{
    "username": "John",
    "samples_per_char": 200,
    "epochs": 50
}
```

### Get Training Status
```http
GET /api/train/status/{username}
```

### Predict Character
```http
POST /api/predict
Content-Type: application/json

{
    "username": "John",
    "image": "<base64_image>"
}
```

### Predict Text
```http
POST /api/predict/text
Content-Type: application/json

{
    "username": "John",
    "image": "<base64_image>"
}
```

### Generate Handwriting
```http
POST /api/generate
Content-Type: application/json

{
    "username": "John",
    "text": "Hello World",
    "char_height": 64,
    "line_spacing": 1.5,
    "variation": 0.1
}
```

### List Users
```http
GET /api/users
```

### List Models
```http
GET /api/models
```

## Model Architectures

| Model | Description | Use Case |
|-------|-------------|----------|
| `simple` | Basic 3-layer CNN | Quick testing |
| `handwriting` | Deeper CNN with dropout | Recommended |
| `residual` | ResNet-style with skip connections | Best accuracy |

## Data Augmentation

The augmentation pipeline includes:

- **Geometric**: Rotation, scaling, shearing
- **Elastic deformation**: Natural handwriting distortion
- **Stroke variation**: Thickness changes
- **Noise**: Gaussian and salt-and-pepper
- **Color transforms**: Brightness, contrast

## Configuration

Edit `configs/training_config.yaml`:

```yaml
training:
  epochs: 50
  batch_size: 32
  learning_rate: 0.001

augmentation:
  samples_per_image: 200
  rotation_range: [-10, 10]
  scale_range: [0.8, 1.2]
  elastic_transform: true
```

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src
```

## Logging

Logs are written to `logs/` directory:
- `handwriting_YYYYMMDD.log` - Daily log files

## Performance Tips

1. **GPU Training**: TensorFlow will auto-detect GPU. Ensure CUDA is installed.
2. **Batch Size**: Increase for faster training if you have enough GPU memory.
3. **Early Stopping**: Enabled by default to prevent overfitting.
4. **Data Augmentation**: More samples = better generalization.

## License

MIT License
