# Handwriting Recognition & Generation

A complete handwriting recognition and generation system featuring a Windows Forms frontend and a Python ML backend with TensorFlow.

![Version](https://img.shields.io/badge/version-2.1.0-blue)
![Python](https://img.shields.io/badge/python-3.8+-green)
![.NET](https://img.shields.io/badge/.NET-4.7.2-purple)
![License](https://img.shields.io/badge/license-MIT-orange)

## Features

### 🖊️ Handwriting to Text
- Capture handwriting samples for all characters (a-z, A-Z, 0-9, special characters)
- Train a personalized CNN model on your handwriting
- Recognize handwritten text from images

### ✍️ Text to Handwriting
- Generate handwritten images from ASCII text using the UI
- Uses your personal handwriting samples
- Configurable character size, line spacing, and variation
- Natural variation for realistic output
- Save images or copy to clipboard

## Architecture

```
HandwritingML/
├── backend/                    # Python ML Backend
│   ├── src/
│   │   ├── api.py             # Flask REST API server
│   │   ├── model.py           # CNN architectures
│   │   ├── train.py           # Training pipeline
│   │   ├── inference.py       # Recognition engine
│   │   ├── augmentation.py    # Data augmentation
│   │   ├── dataset_generator.py
│   │   ├── text_to_handwriting.py  # Generate handwriting
│   │   └── config.py          # Configuration
│   ├── data/
│   │   ├── raw/               # User handwriting samples
│   │   └── processed/         # Augmented datasets
│   ├── models/                # Trained models
│   └── requirements.txt
│
└── frontend/                   # C# Windows Forms App
    └── Handwriting/
        ├── Forms/             # UI Forms (Login, MainMenu, etc.)
        ├── Services/          # API client, UserSession
        ├── Models/            # DTOs
        └── Config/            # App settings
```

## Quick Start

### Prerequisites

- **Python 3.8+** with pip
- **Visual Studio 2019+** or MSBuild
- **.NET Framework 4.7.2**

### 1. Set Up Backend

```bash
cd backend

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the API server
python run_server.py
```

The API will be available at `http://localhost:5000`.

### 2. Build & Run Frontend

```bash
cd frontend/Handwriting

# Build with MSBuild (or open in Visual Studio)
msbuild Handwriting.csproj /p:Configuration=Release

# Run
./bin/Release/Handwriting.exe
```

## Workflow

### Getting Started

1. **Launch the App**: Click "Start Application" on the welcome screen
2. **Login or Create Profile**: 
   - Select an existing profile from the dropdown, OR
   - Enter a new profile name and click "Create & Login"
3. **Main Menu**: Access all features from the main menu

### Training Your Handwriting Model

1. **Capture Samples**: From main menu → "Capture Handwriting Samples" → Draw each character
2. **Save & Upload**: Your profile name is pre-filled → Click "Save"
3. **Train Model**: Click "Train Model" → Wait for completion (~5-30 min)
4. **Recognition Ready**: Your personalized model is now ready

### Recognizing Handwritten Text

1. Go to "Text Recognition"
2. Select your trained profile
3. Upload a handwriting image
4. Click "Convert" to recognize text

### Generating Handwriting from Text

1. Go to "Text → Handwriting" from the main menu
2. Select your profile (must have handwriting samples captured)
3. Enter the text you want to convert
4. Adjust settings:
   - **Character Height**: Size of characters in pixels (24-256)
   - **Line Spacing**: Vertical space between lines (1.0-3.0)
   - **Natural Variation**: Random variation for realistic look (0-100%)
5. Click "Generate" to create the handwriting image
6. Save the image or copy to clipboard

You can also use the API directly:

```bash
# Generate handwriting from text
curl -X POST http://localhost:5000/api/generate \
  -H "Content-Type: application/json" \
  -d '{"username": "YourProfile", "text": "Hello World!", "char_height": 64, "line_spacing": 1.5, "variation": 0.15}'
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/samples/upload` | Upload handwriting samples |
| `POST` | `/api/train` | Start model training |
| `GET` | `/api/train/status/{user}` | Get training status |
| `POST` | `/api/predict` | Predict single character |
| `POST` | `/api/predict/text` | Recognize text from image |
| `POST` | `/api/generate` | Generate handwriting from text |
| `GET` | `/api/users` | List user profiles |
| `GET` | `/api/models` | List trained models |
| `GET` | `/api/health` | Health check |

## Model Architecture

The system offers three CNN architectures:

- **SimpleNet**: Fast training, good for quick prototypes
- **HandwritingNet** (default): Balanced accuracy/speed, recommended
- **ResidualNet**: Highest accuracy, longer training time

Training includes:
- Data augmentation (rotation, scaling, elastic deformation, noise)
- Early stopping to prevent overfitting
- Learning rate reduction on plateau
- Class weighting for imbalanced data
- TensorBoard logging

## Configuration

### Backend (`backend/configs/training_config.yaml`)

```yaml
training:
  epochs: 50
  batch_size: 32
  learning_rate: 0.001

augmentation:
  samples_per_image: 200
  rotation_range: [-10, 10]
  scale_range: [0.8, 1.2]
```

### Frontend (`frontend/Handwriting/App.config`)

```xml
<appSettings>
  <add key="ApiBaseUrl" value="http://localhost:5000"/>
  <add key="ApiTimeoutMinutes" value="30"/>
  <add key="DefaultSamplesPerChar" value="200"/>
</appSettings>
```

## Project History

This project was originally created as a high school computer science project (Atestat) and has been significantly improved:

**Original Version (High School)**
- Basic Windows Forms UI
- Simple image capture
- Manual file-based training

**Current Version (2.1)**
- Complete ML pipeline with TensorFlow
- REST API for frontend-backend communication  
- Advanced data augmentation for robust training
- Text-to-handwriting generation with UI
- User login/profile management system
- Session-based user tracking across forms
- Local sample storage with backend sync
- Modular, well-documented codebase
- Proper software engineering practices

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Author

**Aron Darius-Ioan**

---

Made with ❤️ for handwriting enthusiasts
