# 🖥️ Handwriting Recognition Frontend

Windows Forms desktop application for capturing handwriting samples and recognizing handwritten text.

## 📁 Directory Structure

```
frontend/
├── README.md               # This file
├── Handwriting.sln         # Visual Studio Solution
│
└── Handwriting/
    ├── Handwriting.csproj  # Project file
    ├── App.config          # Application configuration
    ├── Program.cs          # Entry point
    │
    ├── Forms/              # Windows Forms
    │   ├── WelcomeScreen.cs        # Welcome/splash screen
    │   ├── WelcomeScreen.Designer.cs
    │   ├── WelcomeScreen.resx
    │   │
    │   ├── MainMenu.cs             # Main navigation
    │   ├── MainMenu.Designer.cs
    │   ├── MainMenu.resx
    │   │
    │   ├── CharacterInput.cs       # Character drawing canvas
    │   ├── CharacterInput.Designer.cs
    │   ├── CharacterInput.resx
    │   │
    │   ├── TextRecognition.cs      # Image-to-text interface
    │   ├── TextRecognition.Designer.cs
    │   └── TextRecognition.resx
    │
    ├── Services/           # Business logic (planned)
    │   └── (future: MLBridgeService.cs, ProfileService.cs)
    │
    ├── Models/             # Data models (planned)
    │   └── (future: CharacterSample.cs, UserProfile.cs)
    │
    ├── Resources/          # Images, icons, assets
    │
    ├── Properties/         # Assembly info & settings
    │   ├── AssemblyInfo.cs
    │   ├── Resources.resx
    │   ├── Resources.Designer.cs
    │   ├── Settings.settings
    │   └── Settings.Designer.cs
    │
    ├── bin/                # Build output
    │   └── Debug/
    │       └── Handwriting.exe
    │
    └── obj/                # Build intermediates
```

## 🚀 Quick Start

### Prerequisites

- Windows 10/11
- .NET Framework 4.7.2 or higher
- Visual Studio 2017+ (for development)

### Running the Application

**Option 1: Pre-built executable**

```
frontend\Handwriting\bin\Debug\Handwriting.exe
```

**Option 2: Build from source**

1. Open `Handwriting.sln` in Visual Studio
2. Press `F5` to build and run (Debug mode)
3. Or press `Ctrl+F5` to run without debugging

### Using MSBuild (Command Line)

```bash
# Navigate to frontend directory
cd frontend

# Build the solution
msbuild Handwriting.sln /p:Configuration=Debug

# Run the executable
.\Handwriting\bin\Debug\Handwriting.exe
```

## 📋 Forms Overview

### 1. WelcomeScreen

The entry point of the application. Displays:
- Project title
- School and author information
- "Start" button to proceed

### 2. MainMenu

Central navigation hub with two options:
- **Capture Samples** → Opens CharacterInput form
- **Recognize Text** → Opens TextRecognition form

### 3. CharacterInput

Interactive canvas for capturing handwriting samples:
- 76 individual drawing boxes for each character class
- Drawing tools with adjustable pen
- Erase mode for corrections
- Profile name input
- Save functionality (exports to `Samples/{ProfileName}/`)

**Supported Characters:**
| Category | Count | Characters |
|----------|-------|------------|
| Lowercase | 26 | a-z |
| Uppercase | 26 | A-Z |
| Digits | 10 | 0-9 |
| Special | 14 | `! " # $ @ % * / + - . : ; ? < > = ^ ( ) [ ] { }` |

### 4. TextRecognition

Interface for handwriting-to-text conversion:
- Image upload (PNG, JPEG)
- Profile selection dropdown
- Convert button (triggers ML inference)
- Output text display

## 🔧 Configuration

### App.config

Application settings are stored in `App.config`. Modify as needed for:
- Connection strings
- App settings
- Runtime configuration

### Output Directories

Handwriting samples are saved to:
```
{ExecutablePath}\Samples\{ProfileName}\
```

Each character is saved as:
- Lowercase: `a.png`, `b.png`, ...
- Uppercase: `A_upper.png`, `B_upper.png`, ...
- Digits: `0.png`, `1.png`, ...
- Special: `exclamation.png`, `period.png`, ...

## 🔮 Planned Features

- [ ] **MLBridgeService** - REST client to communicate with Python backend
- [ ] **Real-time Recognition** - Live character prediction while drawing
- [ ] **Profile Management** - Load/edit existing profiles
- [ ] **Batch Processing** - Process multiple images at once
- [ ] **Export Options** - Various output formats (TXT, DOCX, PDF)

## 🛠️ Development

### Adding New Forms

1. Right-click `Forms/` folder in Solution Explorer
2. Add → New Item → Windows Form
3. The form will be added to the `Handwriting` namespace

### Adding Services

1. Create new class in `Services/` folder
2. Follow the naming convention: `{Name}Service.cs`
3. Example: `MLBridgeService.cs` for ML backend communication

### Building for Release

```bash
msbuild Handwriting.sln /p:Configuration=Release
```

Output: `frontend\Handwriting\bin\Release\Handwriting.exe`

## 📝 Code Style

- **Naming:** PascalCase for public members, camelCase for private
- **Forms:** One form per file, Designer code auto-generated
- **Namespaces:** All forms use `namespace Handwriting`
