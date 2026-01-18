# Backend Test Suite

Comprehensive test suite for the Handwriting Recognition ML Backend.

## Test Structure

```
tests/
├── conftest.py              # Shared fixtures and helpers
├── test_augmentation.py     # Data augmentation tests
├── test_model.py            # CNN architecture tests
├── test_dataset_generator.py # Dataset generation tests
├── test_inference.py        # Prediction engine tests
├── test_text_to_handwriting.py # Text-to-handwriting tests
├── test_utils.py            # Utility function tests
├── test_api.py              # REST API integration tests
└── README.md                # This file
```

## Running Tests

### Quick Start

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_augmentation.py

# Run specific test class
pytest tests/test_model.py::TestModelCreation

# Run specific test
pytest tests/test_api.py::TestHealthEndpoint::test_health_check
```

### With Coverage

```bash
# Run with coverage report
pytest --cov=src --cov-report=html

# View coverage report
open htmlcov/index.html
```

### Skip Slow Tests

```bash
# Skip tests marked as slow
pytest -m "not slow"

# Skip integration tests
pytest -m "not integration"
```

### Run Only Fast Unit Tests

```bash
pytest -m "not slow and not integration and not gpu"
```

## Test Categories

### Unit Tests

Fast tests that don't require external dependencies:

- `test_augmentation.py` - Image transform functions
- `test_utils.py` - Helper functions
- Model creation (without training)

### Integration Tests

Tests that require the full system:

- `test_api.py` - REST API endpoints
- Full training pipeline

### GPU Tests

Tests that require GPU acceleration (optional):

```bash
pytest -m gpu
```

## Fixtures

Common fixtures are defined in `conftest.py`:

| Fixture | Description |
|---------|-------------|
| `temp_dir` | Temporary directory for test files |
| `sample_data_dir` | Directory with sample character images |
| `sample_grayscale_image` | 64x64 grayscale test image |
| `sample_color_image` | 64x64 RGB test image |
| `sample_batch_images` | Batch of test images for model testing |
| `api_client` | Flask test client |
| `mock_model_dir` | Mock model directory with saved model |

## Writing New Tests

### Test Template

```python
import pytest
import numpy as np

class TestMyFeature:
    """Tests for my feature."""
    
    @pytest.fixture
    def my_fixture(self):
        """Create test data."""
        return np.zeros((64, 64), dtype=np.uint8)
    
    def test_my_function_works(self, my_fixture):
        """Description of what we're testing."""
        # Arrange
        input_data = my_fixture
        
        # Act
        result = my_function(input_data)
        
        # Assert
        assert result is not None
        assert result.shape == (64, 64)
```

### Best Practices

1. **One assertion per test** (when practical)
2. **Descriptive test names**: `test_<what>_<expected>`
3. **Use fixtures** for common setup
4. **Clean up** temporary files
5. **Skip if dependencies missing** using `pytest.mark.skipif`

## Continuous Integration

Tests are designed to run in CI environments:

```yaml
# Example GitHub Actions
- name: Run tests
  run: |
    pip install -r requirements.txt
    pytest --cov=src --cov-report=xml
```

## Test Dependencies

Additional packages for testing:

```
pytest>=7.0.0
pytest-cov>=4.0.0
pytest-timeout>=2.0.0
```

Install with:

```bash
pip install pytest pytest-cov pytest-timeout
```
