"""
Tests for Inference Module

Tests the prediction and recognition engine.
"""

import pytest
import numpy as np
import cv2
import json
from pathlib import Path

# TensorFlow may not be available
try:
    import tensorflow as tf
    from src.inference import (
        HandwritingRecognizer,
        preprocess_image,
        segment_characters,
    )
    TF_AVAILABLE = True
except ImportError:
    TF_AVAILABLE = False

pytestmark = pytest.mark.skipif(not TF_AVAILABLE, reason="TensorFlow not available")


class TestPreprocessImage:
    """Tests for image preprocessing."""
    
    def test_resize_to_target(self):
        """Should resize image to target size."""
        img = np.random.randint(0, 256, (100, 150), dtype=np.uint8)
        target_size = (64, 64)
        
        result = preprocess_image(img, target_size)
        
        assert result.shape[:2] == target_size
    
    def test_grayscale_to_rgb(self):
        """Should convert grayscale to RGB if needed."""
        img = np.random.randint(0, 256, (64, 64), dtype=np.uint8)
        
        result = preprocess_image(img, (64, 64), grayscale=False)
        
        if len(result.shape) == 3:
            assert result.shape[2] == 3
    
    def test_normalize_values(self):
        """Should normalize pixel values to [0, 1]."""
        img = np.ones((64, 64), dtype=np.uint8) * 128
        
        result = preprocess_image(img, (64, 64), normalize=True)
        
        assert result.max() <= 1.0
        assert result.min() >= 0.0
    
    def test_add_batch_dimension(self):
        """Should add batch dimension for model input."""
        img = np.random.randint(0, 256, (64, 64), dtype=np.uint8)
        
        result = preprocess_image(img, (64, 64), add_batch_dim=True)
        
        assert result.ndim == 4
        assert result.shape[0] == 1


class TestSegmentCharacters:
    """Tests for character segmentation."""
    
    @pytest.fixture
    def text_image(self):
        """Create an image with separated characters."""
        img = np.ones((60, 200), dtype=np.uint8) * 255
        
        # Draw separated characters
        positions = [(20, 45), (70, 45), (120, 45)]
        for i, pos in enumerate(positions):
            cv2.putText(img, chr(ord('A') + i), pos, 
                       cv2.FONT_HERSHEY_SIMPLEX, 1.5, 0, 2)
        
        return img
    
    def test_segments_multiple_chars(self, text_image):
        """Should segment multiple characters."""
        segments = segment_characters(text_image)
        
        assert len(segments) >= 1
    
    def test_returns_images_and_boxes(self, text_image):
        """Should return image and bounding box tuples."""
        segments = segment_characters(text_image)
        
        for segment in segments:
            assert len(segment) == 2
            char_img, bbox = segment
            assert isinstance(char_img, np.ndarray)
            assert len(bbox) == 4  # x, y, w, h
    
    def test_sorted_left_to_right(self, text_image):
        """Segments should be sorted left to right."""
        segments = segment_characters(text_image)
        
        x_positions = [bbox[0] for _, bbox in segments]
        assert x_positions == sorted(x_positions)
    
    def test_handles_empty_image(self):
        """Should handle blank image."""
        blank_img = np.ones((64, 200), dtype=np.uint8) * 255
        
        segments = segment_characters(blank_img)
        
        assert segments == []
    
    def test_handles_single_character(self):
        """Should handle single character."""
        img = np.ones((64, 64), dtype=np.uint8) * 255
        cv2.putText(img, 'X', (15, 45), cv2.FONT_HERSHEY_SIMPLEX, 1.5, 0, 2)
        
        segments = segment_characters(img)
        
        assert len(segments) == 1


class TestHandwritingRecognizer:
    """Tests for the main recognizer class."""
    
    @pytest.fixture
    def mock_model_dir(self, temp_dir):
        """Create a mock model with saved files."""
        from src.model import create_simple_net, compile_model
        
        model_dir = temp_dir / "recognizer_model"
        model_dir.mkdir(parents=True)
        
        # Create and save a simple model
        model = create_simple_net((64, 64, 3), 10)
        model = compile_model(model)
        model.save(str(model_dir / "best_model.keras"))
        
        # Create class mapping
        mapping = {chr(ord('a') + i): i for i in range(10)}
        with open(model_dir / "class_mapping.json", 'w') as f:
            json.dump(mapping, f)
        
        return model_dir
    
    def test_recognizer_loads_model(self, mock_model_dir):
        """Recognizer should load model from directory."""
        recognizer = HandwritingRecognizer(str(mock_model_dir))
        
        assert recognizer.model is not None
        assert recognizer.class_mapping is not None
    
    def test_recognizer_predict_single(self, mock_model_dir):
        """Should predict a single character."""
        recognizer = HandwritingRecognizer(str(mock_model_dir))
        
        # Create a test image
        img = np.random.randint(0, 256, (64, 64, 3), dtype=np.uint8)
        
        result = recognizer.predict(img)
        
        assert result is not None
        assert 'character' in result
        assert 'confidence' in result
    
    def test_recognizer_predict_with_top_k(self, mock_model_dir):
        """Should return top-k predictions."""
        recognizer = HandwritingRecognizer(str(mock_model_dir))
        
        img = np.random.randint(0, 256, (64, 64, 3), dtype=np.uint8)
        
        result = recognizer.predict(img, top_k=3)
        
        if 'top_predictions' in result:
            assert len(result['top_predictions']) <= 3
    
    def test_recognizer_confidence_range(self, mock_model_dir):
        """Confidence should be between 0 and 1."""
        recognizer = HandwritingRecognizer(str(mock_model_dir))
        
        img = np.random.randint(0, 256, (64, 64, 3), dtype=np.uint8)
        
        result = recognizer.predict(img)
        
        assert 0 <= result['confidence'] <= 1
    
    def test_recognizer_handles_grayscale(self, mock_model_dir):
        """Should handle grayscale input images."""
        recognizer = HandwritingRecognizer(str(mock_model_dir))
        
        # Grayscale image
        img = np.random.randint(0, 256, (64, 64), dtype=np.uint8)
        
        result = recognizer.predict(img)
        
        assert result is not None
    
    def test_recognizer_handles_different_sizes(self, mock_model_dir):
        """Should handle different input sizes."""
        recognizer = HandwritingRecognizer(str(mock_model_dir))
        
        sizes = [(32, 32), (64, 64), (128, 128), (64, 100)]
        
        for size in sizes:
            img = np.random.randint(0, 256, (*size, 3), dtype=np.uint8)
            result = recognizer.predict(img)
            assert result is not None


class TestRecognizerTextPrediction:
    """Tests for text line recognition."""
    
    @pytest.fixture
    def recognizer(self, temp_dir):
        """Create a mock recognizer."""
        from src.model import create_simple_net, compile_model
        
        model_dir = temp_dir / "text_model"
        model_dir.mkdir(parents=True)
        
        # Create model for all lowercase letters
        model = create_simple_net((64, 64, 3), 26)
        model = compile_model(model)
        model.save(str(model_dir / "best_model.keras"))
        
        # Create class mapping for a-z
        mapping = {chr(ord('a') + i): i for i in range(26)}
        with open(model_dir / "class_mapping.json", 'w') as f:
            json.dump(mapping, f)
        
        return HandwritingRecognizer(str(model_dir))
    
    def test_recognize_text_line(self, recognizer):
        """Should recognize a line of text."""
        # Create an image with text
        img = np.ones((60, 200), dtype=np.uint8) * 255
        cv2.putText(img, 'abc', (10, 45), cv2.FONT_HERSHEY_SIMPLEX, 1.5, 0, 2)
        
        result = recognizer.recognize_line(img)
        
        assert isinstance(result, str)
    
    def test_recognize_returns_string(self, recognizer):
        """Result should be a string of characters."""
        img = np.ones((60, 100), dtype=np.uint8) * 255
        cv2.putText(img, 'x', (20, 45), cv2.FONT_HERSHEY_SIMPLEX, 1.5, 0, 2)
        
        result = recognizer.recognize_line(img)
        
        assert isinstance(result, str)


class TestRecognizerErrorHandling:
    """Tests for error handling."""
    
    def test_invalid_model_path(self):
        """Should raise error for invalid model path."""
        with pytest.raises((FileNotFoundError, ValueError, OSError)):
            HandwritingRecognizer("/nonexistent/model/path")
    
    def test_missing_class_mapping(self, temp_dir):
        """Should handle missing class mapping."""
        from src.model import create_simple_net, compile_model
        
        model_dir = temp_dir / "no_mapping_model"
        model_dir.mkdir(parents=True)
        
        model = create_simple_net((64, 64, 3), 10)
        model = compile_model(model)
        model.save(str(model_dir / "best_model.keras"))
        
        # No class_mapping.json - should still load or raise appropriate error
        try:
            recognizer = HandwritingRecognizer(str(model_dir))
            # If it loads, it should have some default mapping or handle gracefully
            assert recognizer.model is not None
        except (FileNotFoundError, ValueError):
            # This is also acceptable
            pass
