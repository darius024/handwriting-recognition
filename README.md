# ✍️ HandwritingML

A complete handwriting recognition system featuring a Windows Forms desktop application (C#) and a TensorFlow-based machine learning backend (Python).

**Features:**
- 🖊️ **Handwriting to Text** — Convert handwritten images to digital text
- 📝 **Text to Handwriting** — Generate handwritten-style text (planned)
- 🎨 **Sample Capture** — Draw and save handwriting samples for training
- 🧠 **Custom ML Model** — Train personalized handwriting recognition models

---

## 📖 Project Background

| | |
|---|---|
| **Type** | Atestat Informatică (Romanian High School Graduation Project) |
| **School** | Colegiul Național „Gheorghe Lazăr" Sibiu |
| **Author** | Aron Darius-Ioan |
| **Supervisor** | Prof. Stănculescu Adina |
| **Status** | Active development — originally a high school project, now being improved |

---

## 🏗️ Project Structure

```
HandwritingML/
│
├── README.md                           # This file
│
├── frontend/                           # C# Windows Forms Application
│   ├── README.md                       # Frontend documentation
│   ├── Handwriting.sln                 # Visual Studio solution
│   └── Handwriting/
│       ├── Program.cs                  # Application entry point
│       ├── Handwriting.csproj          # Project configuration
│       ├── App.config
│       │
│       ├── Forms/                      # Windows Forms (UI)
│       │   ├── WelcomeScreen.cs        # Splash screen
│       │   ├── MainMenu.cs             # Navigation menu
│       │   ├── CharacterInput.cs       # Character drawing canvas
│       │   └── TextRecognition.cs      # Image-to-text interface
│       │
│       ├── Services/                   # Business logic (planned)
│       ├── Models/                     # Data models (planned)
│       ├── Resources/                  # Assets
│       └── Properties/                 # Assembly info
│
└── backend/                            # Python ML Backend
    ├── README.md                       # Backend documentation
    ├── requirements.txt                # Python dependencies
    ├── setup.py                        # Package setup
    │
    ├── src/                            # Source modules
    │   ├── model.py                    # CNN architecture
    │   ├── data_loader.py              # Dataset utilities
    │   ├── augmentation.py             # Data augmentation
    │   ├── train.py                    # Training script
    │   ├── inference.py                # Prediction module
    │   └── utils.py                    # Helper functions
    │
    ├── notebooks/                      # Jupyter notebooks
    │   └── training.ipynb              # Interactive training
    │
    ├── data/                           # Datasets
    │   ├── raw/                        # Original samples
    │   ├── processed/                  # Preprocessed data
    │   └── splits/                     # Train/val/test splits
    │
    ├── models/                         # Trained models
    │   └── checkpoints/                # Saved weights
    │
    └── configs/                        # Configuration
        └── training_config.yaml        # Hyperparameters
```

---

## 🚀 Quick Start

### Frontend (C# Windows Forms)

**Requirements:** Windows, .NET Framework 4.7.2+, Visual Studio 2017+

```bash
# Option 1: Run pre-built executable
frontend\Handwriting\bin\Debug\Handwriting.exe

# Option 2: Build from source
cd frontend
# Open Handwriting.sln in Visual Studio → Press F5
```

### Backend (Python ML)

**Requirements:** Python 3.8+, CUDA GPU (optional)

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate      # Linux/macOS
venv\Scripts\activate         # Windows

# Install dependencies
pip install -r requirements.txt

# Train the model
cd src
python train.py --data-path ../data/raw --epochs 50

# Or use Jupyter notebook
jupyter notebook notebooks/training.ipynb
```

---

## 🖥️ Application Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                          HANDWRITING ML                              │
│                     Handwriting ↔ Text Conversion                    │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┴───────────────┐
                    │                               │
                    ▼                               ▼
        ┌───────────────────┐           ┌───────────────────┐
        │     FRONTEND      │           │      BACKEND      │
        │   (C# WinForms)   │◄─────────►│     (Python)      │
        └───────────────────┘   REST    └───────────────────┘
                    │           API             │
        ┌───────────┴───────────┐               │
        │                       │               │
        ▼                       ▼               ▼
┌───────────────┐     ┌───────────────┐  ┌───────────────┐
│ CharacterInput│     │TextRecognition│  │   CNN Model   │
│               │     │               │  │  (TensorFlow) │
│ Draw samples  │     │ Upload image  │  │               │
│ Save profile  │     │ Get text      │  │ 76 classes    │
└───────────────┘     └───────────────┘  │ ~208K params  │
        │                     ▲          └───────────────┘
        │                     │                  │
        ▼                     └──────────────────┘
┌───────────────┐                   Inference
│  data/raw/    │
│  {samples}    │────────────────────────────────►
└───────────────┘     Training Data
```

---

## 🧠 ML Model

### Architecture

```
Input (64×64×3 RGB)
    │
    ├─► Conv2D (32 filters) + ReLU + MaxPool
    ├─► Conv2D (64 filters) + ReLU + MaxPool
    ├─► Conv2D (64 filters) + ReLU + MaxPool
    ├─► Flatten
    ├─► Dense (64 units) + ReLU
    └─► Dense (76 units) + Softmax → Output
```

**Parameters:** ~208,780 trainable

### Supported Characters (76 Classes)

| Category | Count | Characters |
|----------|-------|------------|
| Lowercase | 26 | a b c d e f g h i j k l m n o p q r s t u v w x y z |
| Uppercase | 26 | A B C D E F G H I J K L M N O P Q R S T U V W X Y Z |
| Digits | 10 | 0 1 2 3 4 5 6 7 8 9 |
| Special | 14 | ! " # $ @ % * / + - . : ; ? < > = ^ ( ) [ ] { } \ |

---

## 🛠️ Tech Stack

| Component | Technologies |
|-----------|--------------|
| **Frontend** | C#, .NET Framework 4.7.2, Windows Forms |
| **Backend** | Python 3.8+, TensorFlow 2.x, Keras |
| **Image Processing** | OpenCV, PIL |
| **Data Science** | NumPy, Pandas, scikit-learn, Matplotlib |
| **Development** | Visual Studio, Jupyter Notebook, VS Code |

---

## 📁 Documentation

- **[Frontend README](frontend/README.md)** — C# application details, build instructions
- **[Backend README](backend/README.md)** — Python modules, training guide, API reference

---

## 🔮 Roadmap

- [x] Basic C# frontend with sample capture
- [x] CNN model for character classification
- [x] Proper project structure
- [ ] REST API for frontend-backend communication
- [ ] Real-time character prediction
- [ ] Text-to-handwriting generation
- [ ] Multi-user profile management
- [ ] Export to ONNX for cross-platform deployment
- [ ] Modern UI (WPF or .NET MAUI migration)

---

## 📄 License

This project was created for educational purposes as part of the Romanian Baccalaureate examination (Atestat Informatică). Feel free to use for learning and personal projects.

---

## 🙏 Acknowledgments

- **Colegiul Național „Gheorghe Lazăr" Sibiu** — Educational foundation
- **Prof. Stănculescu Adina** — Project supervision
- Open-source community — TensorFlow, OpenCV, .NET

---

<p align="center">
  <i>From a high school graduation project to an evolving ML application.</i>
</p>
