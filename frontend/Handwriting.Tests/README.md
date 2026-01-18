# Frontend Test Suite

Unit tests for the Handwriting Recognition Windows Forms application.

## Test Structure

```
Handwriting.Tests/
├── ApiModelsTests.cs        # DTO/Model class tests
├── ApiServiceTests.cs       # API client tests
├── AppSettingsTests.cs      # Configuration tests
├── TestHelpers.cs           # Test utility methods
├── Properties/
│   └── AssemblyInfo.cs
├── Handwriting.Tests.csproj
└── README.md
```

## Running Tests

### Visual Studio

1. Open `Handwriting.sln` in Visual Studio
2. Build the solution (Ctrl+Shift+B)
3. Open Test Explorer (Test → Test Explorer)
4. Click "Run All Tests"

### Command Line

```powershell
# Using MSTest
vstest.console.exe bin\Debug\Handwriting.Tests.dll

# Using dotnet (if using .NET Core/5+)
dotnet test
```

## Test Categories

### Unit Tests

Fast tests that don't require external dependencies:

- **ApiModelsTests** - Tests for data transfer objects
- **AppSettingsTests** - Tests for configuration reading
- **ApiServiceTests** (validation) - Input validation tests

### Integration Tests

Tests that require a running backend server:

- **ApiServiceIntegrationTests** - Full API communication tests

Integration tests are marked with `[Ignore]` by default. To run them:

1. Start the backend server: `python run_server.py`
2. Remove the `[Ignore]` attribute or run specifically:

```powershell
vstest.console.exe Handwriting.Tests.dll /Tests:ApiServiceIntegrationTests
```

## Test Helpers

The `TestHelpers` class provides utility methods:

| Method | Description |
|--------|-------------|
| `CreateTestBitmap()` | Creates a bitmap with a character |
| `CreateBlankBitmap()` | Creates a blank white bitmap |
| `BitmapToBase64()` | Converts bitmap to base64 |
| `Base64ToBitmap()` | Converts base64 to bitmap |
| `CreateTempDirectory()` | Creates temp directory for tests |
| `CleanupTempDirectory()` | Removes temp directory |
| `GenerateRandomUsername()` | Generates unique test username |

## Test Coverage

### ApiModels Tests

- `ApiResponse` success/error creation
- `TrainingStatus` state properties (IsTraining, IsCompleted, HasError)
- `PredictionResult` confidence validation
- `TextPredictionResult` text handling
- `UserInfo` display name with model indicator
- `GenerateResult` image dimensions

### ApiService Tests

- Singleton pattern verification
- Input validation (null/empty parameters)
- Error handling for server unavailable
- Bitmap conversion roundtrip

### AppSettings Tests

- URL format validation
- Timeout value reasonableness
- Default values availability
- Configuration consistency

## Writing New Tests

### Test Template

```csharp
using Microsoft.VisualStudio.TestTools.UnitTesting;

namespace Handwriting.Tests
{
    [TestClass]
    public class MyFeatureTests
    {
        [TestMethod]
        public void MyMethod_WhenCondition_ExpectedResult()
        {
            // Arrange
            var input = "test";
            
            // Act
            var result = MyClass.MyMethod(input);
            
            // Assert
            Assert.IsNotNull(result);
            Assert.AreEqual("expected", result);
        }
    }
}
```

### Best Practices

1. **Arrange-Act-Assert** pattern
2. **Descriptive method names**: `Method_Scenario_ExpectedResult`
3. **One assertion per test** (when practical)
4. **Dispose resources** in tests using `using` statements
5. **Use TestHelpers** for common operations

## Dependencies

The test project uses:

- **MSTest** (built into Visual Studio)
- References to the main Handwriting project

No additional NuGet packages required for basic testing.

## Continuous Integration

For CI/CD pipelines:

```yaml
# Example Azure DevOps
- task: VSTest@2
  inputs:
    testSelector: 'testAssemblies'
    testAssemblyVer2: '**\Handwriting.Tests.dll'
    searchFolder: '$(System.DefaultWorkingDirectory)'
```
