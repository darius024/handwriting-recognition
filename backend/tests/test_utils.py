"""
Tests for Utility Functions

Tests helper functions used across the project.
"""

import pytest
import numpy as np
import cv2
from pathlib import Path

from src.utils import (
    ensure_directory,
    list_images,
    extract_characters_from_line,
    extract_lines_from_page,
    pad_to_square,
    visualize_predictions,
)


class TestEnsureDirectory:
    """Tests for directory creation."""
    
    def test_creates_new_directory(self, temp_dir):
        """Should create a new directory."""
        new_dir = temp_dir / "new_folder" / "nested"
        result = ensure_directory(str(new_dir))
        
        assert Path(result).exists()
        assert Path(result).is_dir()
    
    def test_existing_directory(self, temp_dir):
        """Should handle existing directory."""
        result = ensure_directory(str(temp_dir))
        
        assert Path(result).exists()
        assert result == str(temp_dir)
    
    def test_returns_path(self, temp_dir):
        """Should return the path for chaining."""
        new_dir = temp_dir / "chain_test"
        result = ensure_directory(str(new_dir))
        
        assert result == str(new_dir)


class TestListImages:
    """Tests for image listing."""
    
    def test_list_png_images(self, temp_dir):
        """Should list PNG images."""
        # Create test images
        for i in range(3):
            img = np.zeros((10, 10), dtype=np.uint8)
            cv2.imwrite(str(temp_dir / f"test_{i}.png"), img)
        
        images = list_images(str(temp_dir))
        
        assert len(images) == 3
        assert all(img.endswith('.png') for img in images)
    
    def test_list_multiple_extensions(self, temp_dir):
        """Should list images with multiple extensions."""
        # Create different image types
        img = np.zeros((10, 10), dtype=np.uint8)
        cv2.imwrite(str(temp_dir / "test.png"), img)
        cv2.imwrite(str(temp_dir / "test.jpg"), img)
        
        images = list_images(str(temp_dir))
        
        assert len(images) == 2
    
    def test_ignores_non_images(self, temp_dir):
        """Should ignore non-image files."""
        # Create image and non-image files
        img = np.zeros((10, 10), dtype=np.uint8)
        cv2.imwrite(str(temp_dir / "test.png"), img)
        
        # Create non-image file
        (temp_dir / "test.txt").write_text("not an image")
        
        images = list_images(str(temp_dir))
        
        assert len(images) == 1
        assert images[0].endswith('.png')
    
    def test_sorted_output(self, temp_dir):
        """Should return sorted list."""
        for name in ['c.png', 'a.png', 'b.png']:
            img = np.zeros((10, 10), dtype=np.uint8)
            cv2.imwrite(str(temp_dir / name), img)
        
        images = list_images(str(temp_dir))
        
        # Should be alphabetically sorted
        filenames = [Path(img).name for img in images]
        assert filenames == sorted(filenames)
    
    def test_empty_directory(self, temp_dir):
        """Should return empty list for empty directory."""
        empty_dir = temp_dir / "empty"
        empty_dir.mkdir()
        
        images = list_images(str(empty_dir))
        
        assert images == []


class TestExtractCharactersFromLine:
    """Tests for character extraction from line images."""
    
    @pytest.fixture
    def line_image(self):
        """Create a sample line image with characters."""
        img = np.ones((50, 200), dtype=np.uint8) * 255
        
        # Draw some character-like shapes
        cv2.rectangle(img, (10, 10), (30, 40), 0, -1)  # Char 1
        cv2.rectangle(img, (50, 10), (70, 40), 0, -1)  # Char 2
        cv2.rectangle(img, (90, 10), (110, 40), 0, -1)  # Char 3
        
        return img
    
    def test_extracts_characters(self, line_image):
        """Should extract multiple characters."""
        characters = extract_characters_from_line(line_image)
        
        assert len(characters) == 3
        
        # Each result is (image, bbox)
        for char_img, bbox in characters:
            assert isinstance(char_img, np.ndarray)
            assert len(bbox) == 4  # x, y, w, h
    
    def test_sorted_left_to_right(self, line_image):
        """Characters should be sorted left to right."""
        characters = extract_characters_from_line(line_image)
        
        x_coords = [bbox[0] for _, bbox in characters]
        assert x_coords == sorted(x_coords)
    
    def test_min_size_filtering(self):
        """Should filter out small noise."""
        img = np.ones((50, 100), dtype=np.uint8) * 255
        
        # Draw a large character and a small dot
        cv2.rectangle(img, (10, 10), (30, 40), 0, -1)  # Large
        cv2.rectangle(img, (60, 20), (62, 22), 0, -1)  # Small (2x2)
        
        characters = extract_characters_from_line(img, min_width=5, min_height=10)
        
        # Should only find the large character
        assert len(characters) == 1
    
    def test_color_image_input(self):
        """Should handle color images."""
        img = np.ones((50, 100, 3), dtype=np.uint8) * 255
        cv2.rectangle(img, (10, 10), (30, 40), (0, 0, 0), -1)
        
        characters = extract_characters_from_line(img)
        
        assert len(characters) >= 1


class TestExtractLinesFromPage:
    """Tests for line extraction from page images."""
    
    @pytest.fixture
    def page_image(self):
        """Create a sample page with multiple lines."""
        img = np.ones((200, 150), dtype=np.uint8) * 255
        
        # Draw text-like lines
        cv2.rectangle(img, (10, 20), (140, 40), 0, -1)   # Line 1
        cv2.rectangle(img, (10, 70), (140, 90), 0, -1)   # Line 2
        cv2.rectangle(img, (10, 120), (140, 140), 0, -1) # Line 3
        
        return img
    
    def test_extracts_lines(self, page_image):
        """Should extract multiple lines."""
        lines = extract_lines_from_page(page_image)
        
        assert len(lines) >= 1  # May merge close lines
    
    def test_sorted_top_to_bottom(self, page_image):
        """Lines should be sorted top to bottom."""
        lines = extract_lines_from_page(page_image)
        
        y_coords = [bbox[1] for _, bbox in lines]
        assert y_coords == sorted(y_coords)
    
    def test_min_height_filtering(self):
        """Should filter out thin lines."""
        img = np.ones((100, 100), dtype=np.uint8) * 255
        
        # Draw a thick line and a thin line
        cv2.rectangle(img, (10, 20), (90, 50), 0, -1)  # Thick (30px)
        cv2.rectangle(img, (10, 70), (90, 75), 0, -1)  # Thin (5px)
        
        lines = extract_lines_from_page(img, min_height=20)
        
        # Should only find the thick line
        assert len(lines) == 1


class TestPadToSquare:
    """Tests for square padding."""
    
    def test_horizontal_image(self):
        """Should pad horizontal image to square."""
        img = np.zeros((30, 50), dtype=np.uint8)
        
        result = pad_to_square(img)
        
        assert result.shape[0] == result.shape[1]
        assert result.shape[0] == 50  # Max of h, w
    
    def test_vertical_image(self):
        """Should pad vertical image to square."""
        img = np.zeros((50, 30), dtype=np.uint8)
        
        result = pad_to_square(img)
        
        assert result.shape[0] == result.shape[1]
        assert result.shape[0] == 50
    
    def test_already_square(self):
        """Should handle already square images."""
        img = np.zeros((50, 50), dtype=np.uint8)
        
        result = pad_to_square(img)
        
        assert result.shape == (50, 50)
    
    def test_fill_color(self):
        """Should use specified fill color."""
        img = np.zeros((30, 50), dtype=np.uint8)
        
        result = pad_to_square(img, fill_color=128)
        
        # Check padding area has fill color
        assert result[0, 0] == 128  # Top padding
    
    def test_color_image(self):
        """Should handle color images."""
        img = np.zeros((30, 50, 3), dtype=np.uint8)
        
        result = pad_to_square(img)
        
        assert result.shape == (50, 50, 3)
    
    def test_content_centered(self):
        """Original content should be centered."""
        img = np.ones((20, 40), dtype=np.uint8) * 100
        
        result = pad_to_square(img, fill_color=255)
        
        # Calculate expected position
        y_offset = (40 - 20) // 2
        x_offset = 0
        
        # Check center area has original content
        assert result[y_offset, x_offset] == 100


class TestVisualizePredictions:
    """Tests for prediction visualization."""
    
    @pytest.fixture
    def sample_data(self):
        """Create sample data for visualization."""
        image = np.ones((100, 200, 3), dtype=np.uint8) * 255
        
        characters = [
            (np.zeros((20, 15), dtype=np.uint8), (10, 30, 15, 20)),
            (np.zeros((20, 15), dtype=np.uint8), (40, 30, 15, 20)),
            (np.zeros((20, 15), dtype=np.uint8), (70, 30, 15, 20)),
        ]
        
        predictions = ['A', 'B', 'C']
        
        return image, characters, predictions
    
    def test_visualization_shape(self, sample_data):
        """Output should have same shape as input."""
        image, characters, predictions = sample_data
        
        result = visualize_predictions(image, characters, predictions)
        
        assert result.shape == image.shape
    
    def test_visualization_modified(self, sample_data):
        """Output should be modified (boxes drawn)."""
        image, characters, predictions = sample_data
        
        result = visualize_predictions(image, characters, predictions)
        
        # Should not be identical to input
        assert not np.array_equal(result, image)
    
    def test_saves_to_file(self, sample_data, temp_dir):
        """Should save visualization to file."""
        image, characters, predictions = sample_data
        output_path = temp_dir / "viz.png"
        
        visualize_predictions(image, characters, predictions, str(output_path))
        
        assert output_path.exists()
