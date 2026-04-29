"""
Pytest Configuration and Fixtures

Shared fixtures for all tests.
"""

import tempfile
import shutil
from pathlib import Path
from typing import Generator

import pytest
import numpy as np
import cv2

# pytest discovers the backend/ directory as rootdir via pytest.ini, which
# puts it on sys.path automatically -- no manual path manipulation needed.


# =============================================================================
# DIRECTORY FIXTURES
# =============================================================================

@pytest.fixture(scope="session")
def project_root() -> Path:
    """Get project root directory."""
    return Path(__file__).parent.parent


@pytest.fixture(scope="function")
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for test files."""
    temp = tempfile.mkdtemp(prefix="handwriting_test_")
    yield Path(temp)
    shutil.rmtree(temp, ignore_errors=True)


@pytest.fixture(scope="function")
def sample_data_dir(temp_dir: Path) -> Path:
    """Create a temporary directory structure with sample data."""
    # Create character directories
    chars = ['a', 'b', 'c', '0', '1']
    
    for char in chars:
        char_dir = temp_dir / char
        char_dir.mkdir(parents=True, exist_ok=True)
        
        # Create a sample image
        img = create_sample_character_image(char)
        cv2.imwrite(str(char_dir / f"{char}.png"), img)
    
    return temp_dir


# =============================================================================
# IMAGE FIXTURES
# =============================================================================

@pytest.fixture(scope="function")
def sample_grayscale_image() -> np.ndarray:
    """Create a sample grayscale image with a character-like shape."""
    img = np.ones((64, 64), dtype=np.uint8) * 255  # White background
    
    # Draw a simple shape (like letter 'L')
    cv2.line(img, (20, 10), (20, 50), 0, 3)  # Vertical line
    cv2.line(img, (20, 50), (45, 50), 0, 3)  # Horizontal line
    
    return img


@pytest.fixture(scope="function")
def sample_color_image() -> np.ndarray:
    """Create a sample color image."""
    img = np.ones((64, 64, 3), dtype=np.uint8) * 255  # White background
    
    # Draw a simple shape in black
    cv2.line(img, (20, 10), (20, 50), (0, 0, 0), 3)
    cv2.line(img, (20, 50), (45, 50), (0, 0, 0), 3)
    
    return img


@pytest.fixture(scope="function")
def sample_batch_images() -> np.ndarray:
    """Create a batch of sample images for model testing."""
    batch_size = 8
    images = np.random.rand(batch_size, 64, 64, 3).astype(np.float32)
    return images


@pytest.fixture(scope="function")
def sample_labels() -> np.ndarray:
    """Create sample labels for model testing."""
    return np.array([0, 1, 2, 3, 0, 1, 2, 3])


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def create_sample_character_image(char: str, size: int = 64) -> np.ndarray:
    """
    Create a sample image with a character drawn on it.
    
    Args:
        char: Character to draw
        size: Image size
        
    Returns:
        Grayscale image with character
    """
    img = np.ones((size, size), dtype=np.uint8) * 255
    
    # Use OpenCV to draw the character
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 1.5
    thickness = 2
    
    # Get text size for centering
    (text_width, text_height), baseline = cv2.getTextSize(
        char, font, font_scale, thickness
    )
    
    # Calculate position to center text
    x = (size - text_width) // 2
    y = (size + text_height) // 2
    
    cv2.putText(img, char, (x, y), font, font_scale, 0, thickness)
    
    return img


def create_sample_dataset(base_dir: Path, num_classes: int = 5, samples_per_class: int = 10):
    """
    Create a sample dataset structure for testing.
    
    Args:
        base_dir: Base directory for dataset
        num_classes: Number of character classes
        samples_per_class: Number of samples per class
    """
    chars = 'abcdefghijklmnopqrstuvwxyz0123456789'[:num_classes]
    
    for split in ['train', 'val', 'test']:
        split_dir = base_dir / split
        
        for char in chars:
            char_dir = split_dir / char
            char_dir.mkdir(parents=True, exist_ok=True)
            
            for i in range(samples_per_class):
                img = create_sample_character_image(char)
                # Add some random noise for variety
                noise = np.random.randint(-20, 20, img.shape, dtype=np.int16)
                img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
                cv2.imwrite(str(char_dir / f"{char}_{i}.png"), img)


# =============================================================================
# MODEL FIXTURES
# =============================================================================

@pytest.fixture(scope="function")
def mock_model_dir(temp_dir: Path) -> Path:
    """Create a mock model directory structure."""
    model_dir = temp_dir / "test_model"
    model_dir.mkdir(parents=True, exist_ok=True)
    
    # Create a mock class mapping file
    class_mapping = {'a': 0, 'b': 1, 'c': 2}
    import json
    with open(model_dir / "class_mapping.json", 'w') as f:
        json.dump(class_mapping, f)
    
    return model_dir


# =============================================================================
# API FIXTURES
# =============================================================================

@pytest.fixture(scope="function")
def api_client():
    """Create a test client for the Flask API."""
    from src.api import app
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


@pytest.fixture(scope="function")
def api_client_with_data(api_client, sample_data_dir):
    """API client with sample data available."""
    # Patch the data directory
    import src.config as config
    original_raw_dir = config.RAW_DATA_DIR
    config.RAW_DATA_DIR = sample_data_dir
    
    yield api_client
    
    # Restore
    config.RAW_DATA_DIR = original_raw_dir
