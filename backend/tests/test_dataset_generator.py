"""
Tests for Dataset Generator Module

Tests dataset creation and augmentation pipeline.
"""

import pytest
import numpy as np
import cv2
from pathlib import Path

from src.dataset_generator import (
    DatasetGenerator,
    normalize_label,
    get_character_mapping,
)


class TestNormalizeLabel:
    """Tests for label normalization."""
    
    def test_lowercase_letters(self):
        """Lowercase letters should remain unchanged."""
        for char in 'abcdefghijklmnopqrstuvwxyz':
            assert normalize_label(char) == char
    
    def test_digits(self):
        """Digits should remain unchanged."""
        for digit in '0123456789':
            assert normalize_label(digit) == digit
    
    def test_special_characters(self):
        """Special characters should be normalized."""
        # Test some special character mappings
        assert normalize_label('!') in ['!', 'exclamation', 'bang']
        assert normalize_label('.') in ['.', 'period', 'dot']
        assert normalize_label('?') in ['?', 'question', 'question_mark']
    
    def test_uppercase_preserved_or_converted(self):
        """Uppercase letters should be handled consistently."""
        result = normalize_label('A')
        # Should either be 'A', 'a', 'A_upper', or similar
        assert result is not None
        assert len(result) > 0


class TestGetCharacterMapping:
    """Tests for character mapping creation."""
    
    def test_returns_dict(self, sample_data_dir):
        """Should return a dictionary."""
        mapping = get_character_mapping(str(sample_data_dir))
        
        assert isinstance(mapping, dict)
    
    def test_mapping_has_indices(self, sample_data_dir):
        """Mapping values should be integers."""
        mapping = get_character_mapping(str(sample_data_dir))
        
        for label, index in mapping.items():
            assert isinstance(index, int)
            assert index >= 0
    
    def test_unique_indices(self, sample_data_dir):
        """All indices should be unique."""
        mapping = get_character_mapping(str(sample_data_dir))
        
        indices = list(mapping.values())
        assert len(indices) == len(set(indices))


class TestDatasetGenerator:
    """Tests for DatasetGenerator class."""
    
    @pytest.fixture
    def generator(self, sample_data_dir, temp_dir):
        """Create a dataset generator."""
        output_dir = temp_dir / "output"
        return DatasetGenerator(
            source_dir=str(sample_data_dir),
            output_dir=str(output_dir),
            samples_per_char=5,  # Small for testing
            target_size=(32, 32),  # Smaller for speed
            grayscale=True
        )
    
    def test_generator_initialization(self, generator):
        """Generator should initialize correctly."""
        assert generator is not None
        assert generator.samples_per_char == 5
        assert generator.target_size == (32, 32)
    
    def test_generator_finds_source_classes(self, generator, sample_data_dir):
        """Generator should find character classes in source."""
        classes = generator.list_source_classes()
        
        assert len(classes) > 0
        # Should match directories we created
        expected = {'a', 'b', 'c', '0', '1'}
        assert set(classes) == expected
    
    def test_generator_creates_output_structure(self, generator):
        """Generator should create train/val/test splits."""
        generator.generate(show_progress=False)
        
        output_path = Path(generator.output_dir)
        assert (output_path / 'train').exists()
        assert (output_path / 'val').exists()
        assert (output_path / 'test').exists()
    
    def test_generator_creates_class_dirs(self, generator):
        """Generator should create class directories."""
        generator.generate(show_progress=False)
        
        output_path = Path(generator.output_dir)
        train_dir = output_path / 'train'
        
        # Should have subdirectories for each class
        class_dirs = [d for d in train_dir.iterdir() if d.is_dir()]
        assert len(class_dirs) > 0
    
    def test_generator_creates_samples(self, generator):
        """Generator should create augmented samples."""
        generator.generate(show_progress=False)
        
        output_path = Path(generator.output_dir)
        train_dir = output_path / 'train'
        
        # Count total samples
        sample_count = sum(
            len(list(class_dir.glob('*.png')))
            for class_dir in train_dir.iterdir()
            if class_dir.is_dir()
        )
        
        assert sample_count > 0
    
    def test_generator_saves_mapping(self, generator):
        """Generator should save class mapping."""
        generator.generate(show_progress=False)
        
        output_path = Path(generator.output_dir)
        mapping_file = output_path / 'class_mapping.json'
        
        assert mapping_file.exists()
    
    def test_generated_images_have_correct_size(self, generator):
        """Generated images should have target size."""
        generator.generate(show_progress=False)
        
        output_path = Path(generator.output_dir)
        
        # Find a generated image
        for img_path in (output_path / 'train').rglob('*.png'):
            img = cv2.imread(str(img_path), cv2.IMREAD_GRAYSCALE)
            assert img.shape == generator.target_size
            break


class TestDatasetGeneratorOptions:
    """Tests for generator configuration options."""
    
    def test_color_mode(self, sample_data_dir, temp_dir):
        """Should support color images."""
        output_dir = temp_dir / "color_output"
        generator = DatasetGenerator(
            source_dir=str(sample_data_dir),
            output_dir=str(output_dir),
            samples_per_char=2,
            target_size=(32, 32),
            grayscale=False
        )
        
        generator.generate(show_progress=False)
        
        # Check an output image
        for img_path in (output_dir / 'train').rglob('*.png'):
            img = cv2.imread(str(img_path))
            assert len(img.shape) == 3  # Color image
            assert img.shape[2] == 3
            break
    
    def test_custom_split_ratio(self, sample_data_dir, temp_dir):
        """Should respect custom split ratios."""
        output_dir = temp_dir / "split_output"
        generator = DatasetGenerator(
            source_dir=str(sample_data_dir),
            output_dir=str(output_dir),
            samples_per_char=10,
            target_size=(32, 32),
            train_split=0.6,
            val_split=0.2,
            test_split=0.2
        )
        
        generator.generate(show_progress=False)
        
        # All three splits should exist
        assert (output_dir / 'train').exists()
        assert (output_dir / 'val').exists()
        assert (output_dir / 'test').exists()
    
    def test_reproducibility_with_seed(self, sample_data_dir, temp_dir):
        """Same seed should produce same results."""
        output_dir1 = temp_dir / "seed_output1"
        output_dir2 = temp_dir / "seed_output2"
        
        for output_dir in [output_dir1, output_dir2]:
            generator = DatasetGenerator(
                source_dir=str(sample_data_dir),
                output_dir=str(output_dir),
                samples_per_char=3,
                target_size=(32, 32),
                random_seed=42
            )
            generator.generate(show_progress=False)
        
        # Count samples in each - should be the same
        count1 = sum(1 for _ in output_dir1.rglob('*.png'))
        count2 = sum(1 for _ in output_dir2.rglob('*.png'))
        
        assert count1 == count2


class TestDatasetGeneratorEdgeCases:
    """Tests for edge cases and error handling."""
    
    def test_empty_source_directory(self, temp_dir):
        """Should handle empty source directory."""
        empty_source = temp_dir / "empty_source"
        empty_source.mkdir()
        output_dir = temp_dir / "empty_output"
        
        generator = DatasetGenerator(
            source_dir=str(empty_source),
            output_dir=str(output_dir),
            samples_per_char=5
        )
        
        # Should not crash, but may produce warning or empty output
        generator.generate(show_progress=False)
    
    def test_single_class(self, temp_dir):
        """Should handle single class."""
        source_dir = temp_dir / "single_source"
        char_dir = source_dir / "a"
        char_dir.mkdir(parents=True)
        
        # Create a sample
        img = np.ones((64, 64), dtype=np.uint8) * 255
        cv2.putText(img, 'a', (20, 45), cv2.FONT_HERSHEY_SIMPLEX, 1, 0, 2)
        cv2.imwrite(str(char_dir / "a.png"), img)
        
        output_dir = temp_dir / "single_output"
        generator = DatasetGenerator(
            source_dir=str(source_dir),
            output_dir=str(output_dir),
            samples_per_char=5
        )
        
        generator.generate(show_progress=False)
        
        # Should still create output
        assert (output_dir / 'train').exists()
    
    def test_nonexistent_source(self, temp_dir):
        """Should handle nonexistent source directory."""
        with pytest.raises((FileNotFoundError, ValueError)):
            DatasetGenerator(
                source_dir="/nonexistent/path/12345",
                output_dir=str(temp_dir / "output"),
                samples_per_char=5
            )
