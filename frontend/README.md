# Frontend — Handwriting Recognition Application

Windows Forms application providing a complete user interface for:
- **User profile management** (login/logout)
- **Handwriting sample capture** (drawing interface)
- **Model training** (with progress tracking)
- **Text recognition** (handwriting → text)
- **Handwriting generation** (text → handwriting)

Built with C# and .NET Framework 4.7.2.

## Architecture

```
Handwriting/
├── Forms/
│   ├── WelcomeScreen.cs        # Application entry/splash screen
│   ├── Login.cs                # User profile selection and creation
│   ├── MainMenu.cs             # Navigation hub with logout
│   ├── CharacterInput.cs       # Handwriting sample capture
│   ├── TextRecognition.cs      # Handwriting → Text conversion
│   └── TextToHandwriting.cs    # Text → Handwriting conversion
├── Services/
│   ├── ApiService.cs           # Thread-safe HTTP client (singleton)
│   └── UserSession.cs          # Current user session management
├── Models/
│   └── ApiModels.cs            # DTOs for API communication
├── Config/
│   └── AppSettings.cs          # Centralized configuration access
├── Properties/
│   ├── AssemblyInfo.cs
│   ├── Resources.resx
│   └── Settings.settings
├── Program.cs                   # Application entry point
├── App.config                   # Configuration file
└── Handwriting.csproj          # MSBuild project file
```

---

## Application Flow

```
┌─────────────────┐
│  WelcomeScreen  │
│  "Start App"    │
└────────┬────────┘
         ▼
┌─────────────────┐
│     Login       │
│  Select/Create  │
│    Profile      │
└────────┬────────┘
         ▼
┌─────────────────┐
│    MainMenu     │──────────────────────────────────────┐
│                 │                                      │
│  ┌───────────┐  │  ┌───────────┐  ┌───────────────┐   │
│  │ Capture   │  │  │ Recognize │  │ Text →        │   │
│  │ Samples   │  │  │ Text      │  │ Handwriting   │   │
│  └─────┬─────┘  │  └─────┬─────┘  └───────┬───────┘   │
│        │        │        │                │           │
│        ▼        │        ▼                ▼           │
│  CharacterInput │  TextRecognition  TextToHandwriting │
│                 │                                      │
│                 │◄─────────────────────────────────────┘
│   [Logout]      │         (Go Back to MainMenu)
└────────┬────────┘
         ▼
       Login
```

---

## Forms Overview

### WelcomeScreen
- Application splash screen
- Single "Start Application" button
- Navigates to Login

### Login
- **Existing Profiles**: Dropdown of local and backend profiles
- **New Profile**: Text input for creating new users
- Profile validation (alphanumeric, spaces, dashes)
- Backend connectivity status indicator

### MainMenu
- Shows current logged-in user
- Navigation buttons:
  - "Capture Handwriting Samples"
  - "Recognize Text"
  - "Text → Handwriting"
- Logout button

### CharacterInput
- Grid of drawing boxes (one per character)
- Characters: a-z, A-Z, 0-9, special symbols (~70 total)
- Drawing tools:
  - Mouse-based drawing with smooth strokes
  - Erase mode toggle
  - Clear all button
- Profile name input (pre-filled from session)
- **Save**: Stores samples locally + uploads to backend
- **Train Model**: Starts backend training with progress polling

### TextRecognition
- Profile selection dropdown
- Image upload (PNG, JPEG, BMP)
- Image preview panel
- Recognition output text box
- Status indicator for recognition progress

### TextToHandwriting
- Profile selection dropdown
- Multi-line text input
- Generation settings:
  - Character height (24-256 px)
  - Line spacing (1.0-3.0x)
  - Natural variation slider (0-100%)
- Large image preview
- Save to file (PNG/JPEG/BMP)
- Copy to clipboard

---

## Services

### UserSession (Static)

Manages the current logged-in user across all forms.

```csharp
// Login
UserSession.Login("ProfileName");

// Check login status
if (UserSession.IsLoggedIn)
{
    string name = UserSession.CurrentUsername;
    string samplesDir = UserSession.UserSamplesDirectory;
}

// Get local profiles (sorted, immutable snapshot)
IReadOnlyList<string> profiles = UserSession.GetLocalProfiles();

// Subscribe to login/logout events
UserSession.LoggedIn  += (_, name) => Console.WriteLine($"Logged in:  {name}");
UserSession.LoggedOut += (_, name) => Console.WriteLine($"Logged out: {name}");

// Logout
UserSession.Logout();
```

### ApiService (Singleton)

Thread-safe HTTP client for all backend communication.

```csharp
var api = ApiService.Instance;

// Health check
bool healthy = await api.CheckHealthAsync();

// User operations
var users = await api.GetUsersAsync();

// Sample upload
var result = await api.UploadSamplesAsync("username", samplesDictionary);

// Training
await api.StartTrainingAsync("username");
var status = await api.GetTrainingStatusAsync("username");

// Recognition
var charResult = await api.PredictCharacterAsync("username", bitmap);
var textResult = await api.PredictTextAsync("username", bitmap);

// Generation
var genResult = await api.GenerateHandwritingAsync(
    "username", 
    "Hello World!", 
    charHeight: 64, 
    lineSpacing: 1.5, 
    variation: 0.15
);
```

---

## Configuration

### App.config

```xml
<?xml version="1.0" encoding="utf-8" ?>
<configuration>
  <appSettings>
    <!-- Backend API -->
    <add key="ApiBaseUrl" value="http://localhost:5000"/>
    <add key="ApiTimeoutMinutes" value="30"/>
    
    <!-- Training Defaults -->
    <add key="DefaultSamplesPerChar" value="200"/>
    <add key="DefaultEpochs" value="50"/>
    <add key="TrainingPollInterval" value="2000"/>
    
    <!-- UI Settings -->
    <add key="PenWidth" value="3"/>
  </appSettings>
</configuration>
```

### AppSettings.cs

Provides strongly-typed access to configuration:

```csharp
string baseUrl = AppSettings.ApiBaseUrl;           // "http://localhost:5000"
TimeSpan timeout = AppSettings.ApiTimeout;         // 30 minutes
int samplesPerChar = AppSettings.DefaultSamplesPerChar;  // 200
int epochs = AppSettings.DefaultEpochs;            // 50
int penWidth = AppSettings.PenWidth;               // 3
```

---

## Building

### Prerequisites

- **Visual Studio 2019+** or **MSBuild**
- **.NET Framework 4.7.2** SDK

### From Visual Studio

1. Open `frontend/Handwriting.sln`
2. Select Build → Build Solution (Ctrl+Shift+B)
3. Run with F5 (Debug) or Ctrl+F5 (without debugging)

### From Command Line

```bash
cd frontend/Handwriting

# Debug build
msbuild Handwriting.csproj /p:Configuration=Debug

# Release build
msbuild Handwriting.csproj /p:Configuration=Release

# Run
./bin/Release/Handwriting.exe
```

---

## Running

### Prerequisites

1. **Start the Python backend:**
   ```bash
   cd backend
   python run_server.py
   ```

2. **Run the frontend:**
   ```bash
   cd frontend/Handwriting
   ./bin/Release/Handwriting.exe
   ```

### First-Time Setup

1. Launch the application
2. Create a new profile (enter name → "Create & Login")
3. Go to "Capture Handwriting Samples"
4. Draw each character in its designated box
5. Click "Save" to upload samples
6. Click "Train Model" and wait for completion
7. Use "Recognize Text" or "Text → Handwriting"

---

## Data Storage

### Local Samples

Samples are stored locally at:
```
{AppPath}/Samples/{ProfileName}/
├── a.png
├── b.png
├── exclamation.png
└── ...
```

### Session Data

User session is maintained in memory (not persisted). Users must log in each time the app starts.

---

## Dependencies

| Package | Purpose |
|---------|---------|
| `System.Net.Http` | HTTP client for API calls |
| `System.Web.Extensions` | JSON serialization (JavaScriptSerializer) |
| `System.Drawing` | Bitmap manipulation |
| `System.Drawing.Drawing2D` | Smooth drawing strokes |
| `System.Configuration` | App.config access |
| `System.Windows.Forms` | UI framework |

---

## Code Conventions

| Convention | Example |
|------------|---------|
| Public members | `PascalCase` |
| Private fields | `_camelCase` |
| Constants | `UPPER_CASE` or `PascalCase` |
| Regions | Group related code logically |
| Async methods | Suffix with `Async` |
| XML comments | All public APIs documented |

---

## Troubleshooting

### "Connection Error" on startup

- Ensure the Python backend is running at `http://localhost:5000`
- Check firewall settings for port 5000
- Verify `ApiBaseUrl` in App.config

### Drawing not working

- Ensure mouse events are captured (click inside the drawing box first)
- Check that erase mode is off (toggle button shows "Erase Off")

### Training stuck at 0%

- Check backend console for errors
- Verify samples were uploaded successfully
- Ensure the backend has write permissions to `models/` directory

### Recognition returning wrong characters

- Ensure the model was trained on your samples
- Try retraining with more samples (`samples_per_char: 500`)
- Check that image quality is good (clear, high contrast)
