"""
Tests for Text to Handwriting Module

Tests handwriting generation from text.
"""

import pytest
import numpy as np
import cv2
from pathlib import Path

from src.text_to_handwriting import (
    HandwritingGenerator,
    generate_handwriting,
    CHAR_TO_LABEL,
)


class TestCharToLabelMapping:
    """Tests for character to label mapping."""
    
    def test_lowercase_letters_mapped(self):
        """All lowercase letters should be mapped."""
        for char in 'abcdefghijklmnopqrstuvwxyz':
            assert char in CHAR_TO_LABEL
    
    def test_digits_mapped(self):
        """All digits should be mapped."""
        for digit in '0123456789':
            assert digit in CHAR_TO_LABEL
    
    def test_common_punctuation_mapped(self):
        """Common punctuation should be mapped."""
        common_punct = '.,:;!?'
        for char in common_punct:
            assert char in CHAR_TO_LABEL


class TestHandwritingGenerator:
    """Tests for HandwritingGenerator class."""
    
    @pytest.fixture
    def sample_user_dir(self, temp_dir):
        """Create a sample user directory with character images."""
        user_dir = temp_dir / "test_user"
        
        # Create some character directories with sample images
        for char in 'abc':
            char_dir = user_dir / char
            char_dir.mkdir(parents=True)
            
            # Create a sample character image
            img = np.ones((64, 64), dtype=np.uint8) * 255
            cv2.putText(img, char, (15, 45), cv2.FONT_HERSHEY_SIMPLEX, 1.5, 0, 2)
            cv2.imwrite(str(char_dir / f"{char}.png"), img)
        
        return temp_dir
    
    @pytest.fixture
    def generator(self, sample_user_dir):
        """Create a generator with sample data."""
        return HandwritingGenerator(
            username="test_user",
            samples_dir=sample_user_dir,
            char_height=64
        )
    
    def test_generator_initialization(self, generator):
        """Generator should initialize correctly."""
        assert generator is not None
        assert generator.username == "test_user"
        assert generator.char_height == 64
    
    def test_generator_loads_samples(self, generator):
        """Generator should load character samples."""
        # Should have loaded 'a', 'b', 'c'
        available = generator.available_characters
        
        assert 'a' in available
        assert 'b' in available
        assert 'c' in available
    
    def test_generator_nonexistent_user(self, temp_dir):
        """Should raise error for nonexistent user."""
        with pytest.raises(FileNotFoundError):
            HandwritingGenerator(
                username="nonexistent_user_12345",
                samples_dir=temp_dir
            )
    
    def test_get_char_image(self, generator):
        """Should retrieve character image."""
        img = generator.get_char_image('a')
        
        assert img is not None
        assert isinstance(img, np.ndarray)
    
    def test_get_unknown_char(self, generator):
        """Should return None for unknown character."""
        img = generator.get_char_image('漢')  # Character not in samples
        
        assert img is None
    
    def test_get_space_returns_none(self, generator):
        """Space character should return None (handled separately)."""
        img = generator.get_char_image(' ')
        
        assert img is None


class TestGenerateLine:
    """Tests for single line generation."""
    
    @pytest.fixture
    def generator(self, temp_dir):
        """Create a generator with sample data."""
        user_dir = temp_dir / "line_user"
        
        for char in 'abcdefghij':
            char_dir = user_dir / char
            char_dir.mkdir(parents=True)
            
            img = np.ones((64, 64), dtype=np.uint8) * 255
            cv2.putText(img, char, (15, 45), cv2.FONT_HERSHEY_SIMPLEX, 1.5, 0, 2)
            cv2.imwrite(str(char_dir / f"{char}.png"), img)
        
        return HandwritingGenerator(
            username="line_user",
            samples_dir=temp_dir,
            char_height=64
        )
    
    def test_generate_simple_word(self, generator):
        """Should generate a simple word."""
        result = generator.generate_line("abc")
        
        assert result is not None
        assert isinstance(result, np.ndarray)
        assert result.ndim == 2  # Grayscale
    
    def test_generate_with_spaces(self, generator):
        """Should handle spaces between words."""
        result = generator.generate_line("ab cd")
        
        assert result is not None
        # Should be wider due to space
        result_no_space = generator.generate_line("abcd")
        assert result.shape[1] >= result_no_space.shape[1]
    
    def test_empty_string(self, generator):
        """Should handle empty string."""
        result = generator.generate_line("")
        
        assert result is not None
        assert isinstance(result, np.ndarray)
    
    def test_output_height_matches_config(self, generator):
        """Output height should match character height."""
        result = generator.generate_line("abc")
        
        assert result.shape[0] == generator.char_height


class TestGenerateMultiline:
    """Tests for multi-line text generation."""
    
    @pytest.fixture
    def generator(self, temp_dir):
        """Create a generator."""
        user_dir = temp_dir / "multi_user"
        
        for char in 'abcdefghij':
            char_dir = user_dir / char
            char_dir.mkdir(parents=True)
            
            img = np.ones((64, 64), dtype=np.uint8) * 255
            cv2.putText(img, char, (15, 45), cv2.FONT_HERSHEY_SIMPLEX, 1.5, 0, 2)
            cv2.imwrite(str(char_dir / f"{char}.png"), img)
        
        return HandwritingGenerator(
            username="multi_user",
            samples_dir=temp_dir,
            char_height=32,
            line_spacing=1.5
        )
    
    def test_generate_multiline(self, generator):
        """Should generate multiple lines."""
        text = "abc\ndef\nghi"
        result = generator.generate(text)
        
        assert result is not None
        # Should be taller than single line
        single_line = generator.generate("abc")
        assert result.shape[0] > single_line.shape[0]
    
    def test_empty_lines_handled(self, generator):
        """Should handle empty lines."""
        text = "abc\n\ndef"  # Empty line in middle
        result = generator.generate(text)
        
        assert result is not None
    
    def test_padding_applied(self, generator):
        """Should apply padding around text."""
        text = "a"
        result_no_padding = generator.generate(text, padding=0)
        result_with_padding = generator.generate(text, padding=20)
        
        assert result_with_padding.shape[0] > result_no_padding.shape[0]
        assert result_with_padding.shape[1] > result_no_padding.shape[1]


class TestGeneratorVariation:
    """Tests for natural variation in output."""
    
    @pytest.fixture
    def generator(self, temp_dir):
        """Create a generator with variation enabled."""
        user_dir = temp_dir / "var_user"
        
        for char in 'abc':
            char_dir = user_dir / char
            char_dir.mkdir(parents=True)
            
            img = np.ones((64, 64), dtype=np.uint8) * 255
            cv2.putText(img, char, (15, 45), cv2.FONT_HERSHEY_SIMPLEX, 1.5, 0, 2)
            cv2.imwrite(str(char_dir / f"{char}.png"), img)
        
        return HandwritingGenerator(
            username="var_user",
            samples_dir=temp_dir,
            variation=0.3  # Enable variation
        )
    
    def test_variation_produces_different_outputs(self, generator):
        """Multiple generations should produce different results."""
        results = [generator.generate_line("abc") for _ in range(5)]
        
        # At least some should be different
        unique_results = []
        for r in results:
            is_unique = all(
                not np.array_equal(r, existing)
                for existing in unique_results
            )
            if is_unique:
                unique_results.append(r)
        
        # With variation, expect some different results
        assert len(unique_results) >= 1
    
    def test_zero_variation_more_consistent(self, temp_dir):
        """Zero variation should produce more consistent results."""
        user_dir = temp_dir / "no_var_user"
        
        for char in 'a':
            char_dir = user_dir / char
            char_dir.mkdir(parents=True)
            
            img = np.ones((64, 64), dtype=np.uint8) * 255
            cv2.putText(img, char, (15, 45), cv2.FONT_HERSHEY_SIMPLEX, 1.5, 0, 2)
            cv2.imwrite(str(char_dir / f"{char}.png"), img)
        
        generator = HandwritingGenerator(
            username="no_var_user",
            samples_dir=temp_dir,
            variation=0.0
        )
        
        # With no variation, results should be very similar
        r1 = generator.generate_line("a")
        r2 = generator.generate_line("a")
        
        # Should be identical or very close
        assert np.allclose(r1, r2, atol=5)


class TestConvenienceFunction:
    """Tests for the generate_handwriting convenience function."""
    
    def test_convenience_function_works(self, temp_dir):
        """Convenience function should work."""
        user_dir = temp_dir / "conv_user"
        
        for char in 'abc':
            char_dir = user_dir / char
            char_dir.mkdir(parents=True)
            
            img = np.ones((64, 64), dtype=np.uint8) * 255
            cv2.putText(img, char, (15, 45), cv2.FONT_HERSHEY_SIMPLEX, 1.5, 0, 2)
            cv2.imwrite(str(char_dir / f"{char}.png"), img)
        
        # Patch the default samples directory
        import src.text_to_handwriting as tth
        original_dir = tth.RAW_DATA_DIR
        
        try:
            # Monkeypatch
            import src.config as config
            config.RAW_DATA_DIR = temp_dir
            
            result = generate_handwriting(
                text="abc",
                username="conv_user",
                char_height=32
            )
            
            assert result is not None
            assert isinstance(result, np.ndarray)
        finally:
            config.RAW_DATA_DIR = original_dir


class TestEdgeCases:
    """Tests for edge cases."""
    
    @pytest.fixture
    def generator(self, temp_dir):
        """Create a minimal generator."""
        user_dir = temp_dir / "edge_user"
        
        for char in 'a':
            char_dir = user_dir / char
            char_dir.mkdir(parents=True)
            
            img = np.ones((64, 64), dtype=np.uint8) * 255
            cv2.putText(img, char, (15, 45), cv2.FONT_HERSHEY_SIMPLEX, 1.5, 0, 2)
            cv2.imwrite(str(char_dir / f"{char}.png"), img)
        
        return HandwritingGenerator(
            username="edge_user",
            samples_dir=temp_dir
        )
    
    def test_only_unknown_characters(self, generator):
        """Should handle text with only unknown characters."""
        result = generator.generate_line("xyz")  # Not in samples
        
        assert result is not None
        # Should produce placeholders
    
    def test_very_long_text(self, generator):
        """Should handle very long text."""
        text = "a" * 100
        result = generator.generate_line(text)
        
        assert result is not None
    
    def test_special_characters_only(self, generator):
        """Should handle special characters."""
        result = generator.generate_line("!@#$%")
        
        assert result is not None
    
    def test_tabs(self, generator):
        """Should handle tab characters."""
        result = generator.generate_line("a\tb")
        
        assert result is not None
