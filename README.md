# Handwriting Recognition & Generation System

A **bidirectional** handwriting system that converts handwriting to text AND text to handwriting. This project demonstrates a cost-efficient approach to personalized handwriting recognition by training user-specific models on minimal data samples.

> A personalized handwriting recognition and generation system

![Python](https://img.shields.io/badge/python-3.8+-green)
![.NET](https://img.shields.io/badge/.NET-4.7.2-purple)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.x-orange)

---

## Project Scope & Motivation

Traditional handwriting recognition systems (like Google's or Microsoft's) require massive datasets with millions of samples from thousands of users. This makes them:
- Expensive to train and maintain
- Generic (not personalized to individual handwriting styles)
- Overkill for personal or small-scale use cases

**This project takes a different approach:**

Instead of training on millions of generic samples, we train **personalized models** on a single user's handwriting. By capturing just **one sample per character** (≈70 characters total), we use **data augmentation** to generate thousands of synthetic training samples. This approach is:

| Aspect | Traditional Approach | This Project |
|--------|---------------------|--------------|
| Training Data | Millions of samples | ~70 samples per user |
| Model Scope | Universal | User-specific |
| Accuracy | High for average handwriting | Very high for the specific user |
| Training Time | Days/weeks on GPU clusters | 5-30 minutes on consumer hardware |
| Cost | High (infrastructure + data collection) | Minimal (runs locally) |

---

## Bidirectional Conversion

This system works in **both directions**:

### Direction 1: Handwriting → Text (Recognition)

```
┌─────────────────┐    ┌──────────────────┐    ┌──────────────┐
│  Handwritten    │ →  │  Trained CNN     │ →  │  Digital     │
│  Image          │    │  Model           │    │  Text        │
└─────────────────┘    └──────────────────┘    └──────────────┘
```

**How it works:**
1. User draws handwriting samples for each character (a-z, A-Z, 0-9, symbols)
2. The system applies **data augmentation** (rotation, scaling, elastic deformation, noise) to generate ~200 variations per character
3. A **Convolutional Neural Network (CNN)** is trained on these augmented samples
4. For recognition, the input image is segmented into individual characters
5. Each character is classified by the trained CNN
6. Results are combined into the final text output

### Direction 2: Text → Handwriting (Generation)

```
┌─────────────────┐    ┌──────────────────┐    ┌──────────────┐
│  Digital        │ →  │  Sample Library  │ →  │  Handwritten │
│  Text           │    │  + Variation     │    │  Image       │
└─────────────────┘    └──────────────────┘    └──────────────┘
```

**How it works:**
1. The system uses the user's **original handwriting samples** as a font library
2. For each character in the input text, it retrieves the corresponding sample
3. Characters are resized to a consistent height while maintaining aspect ratio
4. **Natural variation** is applied (slight rotation, vertical offset, spacing variation)
5. Characters are concatenated horizontally with appropriate spacing
6. Multi-line text is handled with configurable line spacing
7. The result is a realistic handwritten image in the user's own style

---

## System Architecture

```
HandwritingML/
├── backend/                        # Python ML Backend (Flask + TensorFlow)
│   ├── src/
│   │   ├── api.py                 # REST API server
│   │   ├── model.py               # CNN architectures (Simple, Handwriting, Residual)
│   │   ├── train.py               # Training pipeline with callbacks
│   │   ├── inference.py           # Character recognition engine
│   │   ├── augmentation.py        # Data augmentation transforms
│   │   ├── dataset_generator.py   # Synthetic dataset creation
│   │   ├── text_to_handwriting.py # Handwriting image generation
│   │   ├── data_loader.py         # Dataset loading utilities
│   │   ├── labels.py              # Canonical character ↔ folder/label codec
│   │   ├── logging_config.py      # Logging setup
│   │   ├── utils.py               # Shared helpers (segmentation, IO)
│   │   └── config.py              # Configuration management
│   ├── data/
│   │   ├── raw/                   # Original user samples (1 per character)
│   │   └── processed/             # Augmented training datasets
│   ├── models/                    # Trained model checkpoints
│   │   └── {username}_model/
│   │       ├── best_model.keras   # Best checkpoint by val_accuracy
│   │       └── labels.json        # Character label mappings
│   ├── pyproject.toml             # PEP 621 packaging metadata
│   └── requirements.txt
│
└── frontend/                       # C# Windows Forms Application
    └── Handwriting/
        ├── Forms/
        │   ├── WelcomeScreen.cs   # Application entry screen
        │   ├── Login.cs           # User profile selection/creation
        │   ├── MainMenu.cs        # Navigation hub
        │   ├── CharacterInput.cs  # Sample capture interface
        │   ├── TextRecognition.cs # Handwriting → Text UI
        │   └── TextToHandwriting.cs # Text → Handwriting UI
        ├── Services/
        │   ├── ApiService.cs      # Backend API client
        │   └── UserSession.cs     # User session management
        ├── Models/                # Data transfer objects
        └── Config/                # Application settings
```

---

## Data Pipeline

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              DATA PIPELINE                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌─────────────┐                                                            │
│  │ USER DRAWS  │  One sample per character (~70 total)                      │
│  │ SAMPLES     │  Stored in: data/raw/{username}/                           │
│  └──────┬──────┘                                                            │
│         │                                                                    │
│         ▼                                                                    │
│  ┌─────────────┐                                                            │
│  │ AUGMENTATION│  Each sample → 200 variations                              │
│  │ ENGINE      │  Transforms: rotation, scale, shear, elastic, noise        │
│  └──────┬──────┘  Output: data/processed/{username}_dataset/                │
│         │                                                                    │
│         ▼                                                                    │
│  ┌─────────────┐                                                            │
│  │ CNN TRAINING│  6-conv handwriting net (3 conv blocks × 2 layers) with     │
│  │             │  batch norm and dropout. Early stopping, LR reduction,      │
│  └──────┬──────┘  best-checkpoint saving. Output:                            │
│         │         models/{username}_model/best_model.keras                   │
│         │                                                                    │
│         ▼                                                                    │
│  ┌─────────────────────────────────────────────────────────────────┐        │
│  │                     INFERENCE ENGINE                             │        │
│  ├──────────────────────────┬──────────────────────────────────────┤        │
│  │  RECOGNITION             │  GENERATION                          │        │
│  │  - Segment input image   │  - Load original samples             │        │
│  │  - Classify each char    │  - Map text to samples               │        │
│  │  - Combine to text       │  - Apply natural variation           │        │
│  │                          │  - Render to image                   │        │
│  └──────────────────────────┴──────────────────────────────────────┘        │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Getting Started

### Prerequisites

- **Python 3.8+** with pip
- **Visual Studio 2019+** or MSBuild (for Windows frontend)
- **.NET Framework 4.7.2**
- **GPU** (optional, but recommended for faster training)

### 1. Backend Setup

```bash
cd backend

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate      # Linux/macOS
# venv\Scripts\activate       # Windows

# Install dependencies
pip install -r requirements.txt

# Start the API server
python run_server.py
```

The API server starts at `http://localhost:5000`.

### 2. Frontend Setup

```bash
cd frontend/Handwriting

# Build with MSBuild
msbuild Handwriting.csproj /p:Configuration=Release

# Or open Handwriting.sln in Visual Studio and build

# Run the application
./bin/Release/Handwriting.exe
```

---

## Usage Guide

### Step 1: Create Your Profile

1. Launch the application
2. Click "Start Application" on the welcome screen
3. Enter a profile name and click "Create & Login"
4. Or select an existing profile and click "Login"

### Step 2: Capture Handwriting Samples

1. From the main menu, click **"Capture Handwriting Samples"**
2. Draw each character in its designated box using your mouse
3. Cover all characters: lowercase (a-z), uppercase (A-Z), digits (0-9), and symbols
4. Click **"Save"** to store samples locally and upload to the backend
5. Click **"Train Model"** to start the training process (5-30 minutes)

### Step 3: Use Recognition (Handwriting → Text)

1. From the main menu, click **"Recognize Text"**
2. Select your trained profile
3. Upload an image containing your handwriting
4. Click **"Convert"** to recognize the text

### Step 4: Use Generation (Text → Handwriting)

1. From the main menu, click **"Text → Handwriting"**
2. Select your profile (must have samples captured)
3. Enter the text you want to convert
4. Adjust settings:
   - **Character Height**: Size in pixels (24-256)
   - **Line Spacing**: Multiplier for line gaps (1.0-3.0)
   - **Natural Variation**: Randomness for realism (0-100%)
5. Click **"Generate"**
6. Save the resulting image or copy to clipboard

---

## API Reference

The backend exposes a REST API for all operations:

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/samples/upload` | Upload handwriting samples (base64 images). Optional `replace_existing: true` wipes prior glyph folders before writing. |
| `GET`  | `/api/samples/{username}` | Per-character sample counts for a user. |
| `POST` | `/api/train` | Start model training for a user |
| `GET` | `/api/train/status/{username}` | Check training progress (now includes per-epoch `metrics`, `epoch`, `total_epochs`) |
| `POST` | `/api/predict` | Recognize a single character (returns `prediction`, `confidence`, `top_5`) |
| `POST` | `/api/predict/text` | Recognize text from a multi-character image |
| `POST` | `/api/generate` | Generate handwriting image from text (returns `available_chars`) |
| `GET` | `/api/generate/available/{username}` | List available characters for a user |
| `GET` | `/api/users` | List all user profiles |
| `GET` | `/api/models` | List trained models |
| `GET` | `/api/health` | Server health check |

> The server binds to `127.0.0.1` by default. Use `python run_server.py --host 0.0.0.0`
> only when you intentionally want to expose the API on every interface. CORS
> origins and the per-request image-decode cap are tunable via the
> `HANDWRITING_CORS_ORIGINS` and `HANDWRITING_MAX_IMAGE_BYTES` env vars
> (see [backend/README.md](backend/README.md)).

### Example: Generate Handwriting via API

```bash
curl -X POST http://localhost:5000/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "username": "MyProfile",
    "text": "Hello World!\nThis is my handwriting.",
    "char_height": 64,
    "line_spacing": 1.5,
    "variation": 0.15
  }'
```

Response:
```json
{
  "success": true,
  "image": "<base64-encoded-png>",
  "width": 856,
  "height": 180,
  "available_chars": ["a", "b", "c", "..."]
}
```

---

## Neural Network Architecture

Three CNN architectures are available, selectable via configuration:

### SimpleNet (Fast)
- 2 convolutional layers (32, 64 filters)
- 1 fully connected layer (128 units)
- Best for: Quick testing, limited hardware

### HandwritingNet (Default, Recommended)
- 6 convolutional layers organised as 3 blocks (32-32, 64-64, 128-128 filters)
- Batch normalization after each conv layer, MaxPool between blocks
- 2 fully connected layers (256, 128 units)
- Dropout (40%) for regularization
- Best for: Production use, good accuracy/speed balance

### ResidualNet (High Accuracy)
- Residual connections for deeper training
- 4 convolutional blocks with skip connections
- Best for: Maximum accuracy, longer training time

### Training Features

- **Data Augmentation**: Rotation (±15°), scaling (85-115%), shear, elastic deformation, Gaussian noise, blur, brightness/contrast adjustment
- **Early Stopping**: Stops training when validation accuracy plateaus (patience: 15 epochs)
- **Learning Rate Reduction**: Reduces LR when validation loss plateaus (patience: 5 epochs)
- **Class Weighting**: Handles imbalanced character frequencies
- **Checkpointing**: Saves best model based on validation accuracy

---

## Configuration

### Backend Configuration

Located at `backend/configs/training_config.yaml`:

```yaml
dataset:
  samples_per_char: 200          # Augmented samples per character
  train_split: 0.7
  val_split: 0.15
  test_split: 0.15
  image:
    target_size: [64, 64]
    grayscale: true

training:
  epochs: 50
  batch_size: 32
  learning_rate: 0.001
  patience_early_stop: 15
  patience_reduce_lr: 5

augmentation:
  rotation_range: [-15, 15]
  scale_range: [0.85, 1.15]
  elastic_alpha: 25
  elastic_sigma: 4
```

### Frontend Configuration

Located at `frontend/Handwriting/App.config`:

```xml
<appSettings>
  <add key="ApiBaseUrl" value="http://localhost:5000"/>
  <add key="ApiTimeoutMinutes" value="30"/>
  <add key="DefaultSamplesPerChar" value="200"/>
  <add key="DefaultEpochs" value="50"/>
</appSettings>
```

---

## Technical Highlights

### Cost Efficiency

| Metric | Value |
|--------|-------|
| Samples needed per user | ~70 (one per character) |
| Training time | 5-30 minutes |
| Model size | ~5 MB |
| Hardware required | Any modern CPU (GPU optional) |
| Cloud costs | $0 (runs locally) |

### Key Techniques

1. **Aggressive Data Augmentation**: Transforms 70 samples into 14,000+ training images
2. **Transfer Learning Ready**: Architecture supports fine-tuning from pre-trained weights
3. **Lightweight Inference**: Models can run on CPU with <100ms latency per character
4. **Stateless API**: Backend is horizontally scalable for multi-user deployments

---

## Limitations & Future Work

### Current Limitations

- Supports individual character recognition (not cursive/connected writing)
- Requires manual segmentation for multi-character images
- Windows-only frontend (backend is cross-platform)
- Single user per training session

### Potential Improvements

- Cursive handwriting support using sequence models (LSTM/Transformer)
- Automatic line and word segmentation
- Cross-platform frontend (web or mobile)
- Real-time recognition from webcam/tablet input
- Transfer learning between users for faster training
