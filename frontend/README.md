# Handwriting Recognition Frontend

A Windows Forms application for capturing handwriting samples and recognizing handwritten text using a trained ML model.

## Architecture

```
Handwriting/
├── Config/
│   └── AppSettings.cs         # Centralized configuration management
├── Models/
│   └── ApiModels.cs           # DTOs for API requests/responses
├── Services/
│   └── ApiService.cs          # Singleton HTTP client for backend API
├── Forms/
│   ├── WelcomeScreen.cs       # Welcome/splash screen
│   ├── MainMenu.cs            # Main navigation menu
│   ├── CharacterInput.cs      # Handwriting sample capture form
│   └── TextRecognition.cs     # Text recognition form
├── Properties/
│   ├── AssemblyInfo.cs
│   ├── Resources.resx
│   └── Settings.settings
├── Program.cs                  # Application entry point
├── App.config                  # Application configuration
└── Handwriting.csproj         # Project file
```

## Features

### Character Input Form
- Draw handwriting samples for all characters (a-z, A-Z, 0-9, special characters)
- Toggle eraser mode for corrections
- Clear all drawings at once
- Save samples locally and upload to backend
- Train model directly from the UI with progress tracking

### Text Recognition Form
- Upload handwritten images (PNG, JPEG, BMP)
- Select from available trained profiles
- Convert handwriting to text using trained models
- Fallback to single character prediction

## Configuration

Application settings are stored in `App.config` and accessed via `AppSettings.cs`:

```xml
<appSettings>
    <!-- API Configuration -->
    <add key="ApiBaseUrl" value="http://localhost:5000"/>
    <add key="ApiTimeoutMinutes" value="30"/>
    
    <!-- Training Settings -->
    <add key="DefaultSamplesPerChar" value="200"/>
    <add key="DefaultEpochs" value="50"/>
    <add key="TrainingPollInterval" value="2000"/>
    
    <!-- UI Settings -->
    <add key="PenWidth" value="3"/>
</appSettings>
```

## API Service

The `ApiService` class is a thread-safe singleton that handles all communication with the Python backend:

```csharp
// Singleton access
var api = ApiService.Instance;

// Upload handwriting samples
var result = await api.UploadSamplesAsync("username", samplesDictionary);

// Start training
var trainResult = await api.StartTrainingAsync("username");

// Poll training status
var status = await api.GetTrainingStatusAsync("username");

// Predict text from image
var prediction = await api.PredictTextAsync("username", bitmap);
```

### API Endpoints Used

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/users` | List user profiles |
| GET | `/api/train/status/{username}` | Get training status |
| POST | `/api/samples/upload` | Upload handwriting samples |
| POST | `/api/train` | Start model training |
| POST | `/api/predict` | Predict single character |
| POST | `/api/predict/text` | Predict text from image |

## Building

### Requirements
- Visual Studio 2019+ or MSBuild
- .NET Framework 4.7.2

### Build from Command Line
```bash
cd frontend/Handwriting
msbuild Handwriting.csproj /p:Configuration=Release
```

### Build from Visual Studio
1. Open `Handwriting.sln` in Visual Studio
2. Build → Build Solution (Ctrl+Shift+B)

## Running

### Prerequisites
1. Start the Python backend server:
   ```bash
   cd backend
   python run_server.py
   ```

2. Run the frontend:
   - From Visual Studio: Press F5
   - From command line: `bin\Debug\Handwriting.exe`

### Workflow

1. **Capture Samples**: Draw your handwriting for each character
2. **Save & Upload**: Enter profile name and click Save
3. **Train Model**: Click "Train Model" and wait for completion
4. **Recognize Text**: Go to Text Recognition, upload an image, and convert

## Code Style

- **Naming**: PascalCase for public members, _camelCase for private fields
- **Regions**: Group related code into logical regions
- **Documentation**: XML comments for public APIs
- **Async**: Use async/await for all I/O operations
- **Disposal**: Implement IDisposable where needed, use `using` statements

## Dependencies

- `System.Net.Http` - HTTP client
- `System.Web.Extensions` - JSON serialization (JavaScriptSerializer)
- `System.Drawing` - Image handling
- `System.Configuration` - App.config access
- `System.Windows.Forms` - UI framework
