# ✍️ HandwritingML

A complete handwriting recognition system featuring a Windows Forms desktop application (C#) connected to a TensorFlow-based machine learning backend (Python) via REST API.

## 🎯 Features

- 🖊️ **Handwriting to Text** — Convert handwritten images to digital text
- 📝 **Text to Handwriting** — Generate handwritten-style text (planned)
- 🎨 **Sample Capture** — Draw and save handwriting samples in the app
- 🧠 **Custom ML Model** — Train personalized recognition models from just 1 sample per character
- 🔄 **Lazy Training** — Start training from the UI with one button click
- 🌐 **REST API** — Frontend and backend communicate via HTTP

---

## 📖 Project Background

| | |
|---|---|
| **Type** | Atestat Informatică (Romanian High School Graduation Project) |
| **School** | Colegiul Național „Gheorghe Lazăr" Sibiu |
| **Author** | Aron Darius-Ioan |
| **Supervisor** | Prof. Stănculescu Adina |
| **Status** | Active development |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         HANDWRITING ML                               │
└─────────────────────────────────────────────────────────────────────┘
                                 │
           ┌─────────────────────┴─────────────────────┐
           │                                           │
           ▼                                           ▼
┌─────────────────────┐                    ┌─────────────────────┐
│   C# FRONTEND       │                    │   PYTHON BACKEND    │
│   (Windows Forms)   │◄──── REST API ────►│   (Flask + TF)      │
├─────────────────────┤   localhost:5000   ├─────────────────────┤
│ • CharacterInput    │                    │ • api.py            │
│   - Draw characters │     POST /upload   │ • dataset_generator │
│   - Save samples    │ ─────────────────► │ • augmentation      │
│   - Train model     │     POST /train    │ • train.py          │
│                     │ ─────────────────► │ • model.py          │
│ • TextRecognition   │                    │ • inference.py      │
│   - Upload image    │     POST /predict  │                     │
│   - Get text        │ ◄───────────────── │ CNN: ~200K params   │
└─────────────────────┘                    └─────────────────────┘
```

---

## 🚀 Quick Start

### Step 1: Start the Backend

```bash
cd backend

# Install dependencies (first time)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Start the API server
python run_server.py
# Or: cd src && python api.py
```

Server runs on http://localhost:5000

### Step 2: Run the Frontend

```bash
cd frontend

# Open Handwriting.sln in Visual Studio and press F5
# Or run the pre-built executable:
.\Handwriting\bin\Debug\Handwriting.exe
```

### Step 3: Draw Your Handwriting

1. Go to **"Make Handwriting"** in the app
2. Draw each character in the boxes
3. Enter your profile name
4. Click **"Save"** to upload samples

### Step 4: Train Your Model

1. Click **"Train Model"** in the CharacterInput form
2. Wait 5-30 minutes for training to complete
3. You'll see a success message when done

### Step 5: Recognize Text

1. Go to **"Transform Text"**
2. Select your profile
3. Upload a handwritten image
4. Click **"Convert"** to get the recognized text

---

## 📁 Project Structure

```
HandwritingML/
│
├── README.md
│
├── frontend/                           # C# Windows Forms
│   ├── Handwriting.sln
│   └── Handwriting/
│       ├── Forms/
│       │   ├── WelcomeScreen.cs
│       │   ├── MainMenu.cs
│       │   ├── CharacterInput.cs       # Draw + Train
│       │   └── TextRecognition.cs      # Predict
│       └── Services/
│           └── ApiService.cs           # REST client
│
└── backend/                            # Python ML
    ├── run_server.py                   # Easy server launcher
    ├── start_server.bat                # Windows launcher
    ├── start_server.sh                 # macOS/Linux launcher
    ├── requirements.txt
    │
    ├── src/
    │   ├── api.py                      # Flask REST API
    │   ├── augmentation.py             # Data augmentation
    │   ├── dataset_generator.py        # Generate training data
    │   ├── model.py                    # CNN architectures
    │   ├── train.py                    # Training pipeline
    │   ├── inference.py                # Predictions
    │   └── config.py                   # Configuration
    │
    ├── data/
    │   ├── raw/                        # Original samples
    │   └── processed/                  # Augmented datasets
    │
    └── models/                         # Trained models
        └── {username}_model/
            └── best_model.keras
```

---

## 🔌 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/samples/upload` | POST | Upload handwriting samples |
| `/api/train` | POST | Start training for a user |
| `/api/train/status/{username}` | GET | Get training status |
| `/api/predict` | POST | Predict single character |
| `/api/predict/text` | POST | Predict text from image |
| `/api/users` | GET | List all users |

---

## 🧠 How It Works

### 1. Data Augmentation

Takes ONE sample per character and generates 200+ variations:
- Rotation (±15°)
- Shearing (italic slant)
- Elastic deformation (stroke variations)
- Stroke thickness (erosion/dilation)
- Noise and blur

**Result:** 62 characters × 200 samples = **12,400 training images**

### 2. CNN Model

```
Input (64×64×1 grayscale)
    │
    ├─► Conv(32) → Conv(32) → MaxPool
    ├─► Conv(64) → Conv(64) → MaxPool
    ├─► Conv(128) → Conv(128) → MaxPool
    ├─► GlobalAvgPool → Dense(256)
    └─► Dense(62) → Softmax
    
Parameters: ~200,000
```

### 3. Training

- Batch size: 32
- Epochs: 50 (with early stopping)
- Optimizer: Adam
- Time: 5-30 minutes (depending on hardware)

### 4. Accuracy

| Metric | Expected |
|--------|----------|
| Test Accuracy | 85-92% |
| Top-3 Accuracy | 95-98% |
| Top-5 Accuracy | 97-99% |

---

## 🛠️ Tech Stack

| Component | Technologies |
|-----------|--------------|
| **Frontend** | C#, .NET Framework 4.7.2, Windows Forms |
| **Backend** | Python 3.8+, Flask, TensorFlow 2.x |
| **ML** | Keras CNN, OpenCV |
| **Communication** | REST API (JSON) |

---

## 📚 Documentation

- **[Frontend README](frontend/README.md)** — C# app, API client, UI setup
- **[Backend README](backend/README.md)** — Python modules, training, augmentation

---

## 🔮 Roadmap

- [x] C# frontend with drawing canvas
- [x] Python ML backend with training pipeline
- [x] REST API for frontend-backend communication
- [x] Handwriting-specific data augmentation
- [x] Lazy training from UI
- [ ] Real-time character prediction while drawing
- [ ] Text-to-handwriting generation
- [ ] Web-based frontend alternative
- [ ] Mobile app support

---

## 📄 License

Created for educational purposes as part of the Romanian Baccalaureate examination (Atestat Informatică).

---

<p align="center">
  <i>Draw once, train, and recognize forever.</i>
</p>
