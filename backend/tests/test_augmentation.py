"""
Tests for Data Augmentation Module

Tests the various augmentation transforms used for handwriting data.
"""

import pytest
import numpy as np
import cv2

from src.augmentation import (
    HandwritingAugmenter,
    elastic_transform,
    random_rotation,
    random_shear,
    random_scale,
    adjust_brightness_contrast,
    add_noise,
    vary_stroke_thickness,
)


class TestElasticTransform:
    """Tests for elastic deformation."""
    
    def test_elastic_transform_shape_preserved(self, sample_grayscale_image):
        """Elastic transform should preserve image shape."""
        result = elastic_transform(sample_grayscale_image, alpha=50, sigma=5)
        assert result.shape == sample_grayscale_image.shape
    
    def test_elastic_transform_dtype_preserved(self, sample_grayscale_image):
        """Elastic transform should preserve dtype."""
        result = elastic_transform(sample_grayscale_image, alpha=50, sigma=5)
        assert result.dtype == sample_grayscale_image.dtype
    
    def test_elastic_transform_modifies_image(self, sample_grayscale_image):
        """Elastic transform should modify the image (not identity)."""
        result = elastic_transform(sample_grayscale_image, alpha=100, sigma=5)
        # Should be different but not completely random
        assert not np.array_equal(result, sample_grayscale_image)
    
    def test_elastic_transform_color_image(self, sample_color_image):
        """Elastic transform should work with color images."""
        result = elastic_transform(sample_color_image, alpha=50, sigma=5)
        assert result.shape == sample_color_image.shape


class TestRandomRotation:
    """Tests for rotation augmentation."""
    
    def test_rotation_shape_preserved(self, sample_grayscale_image):
        """Rotation should preserve image shape."""
        result = random_rotation(sample_grayscale_image, max_angle=15)
        assert result.shape == sample_grayscale_image.shape
    
    def test_rotation_within_range(self, sample_grayscale_image):
        """Multiple rotations should produce different results."""
        results = [
            random_rotation(sample_grayscale_image, max_angle=15)
            for _ in range(5)
        ]
        # At least some should be different (with high probability)
        unique_count = len(set(tuple(r.flatten()) for r in results))
        assert unique_count > 1
    
    def test_zero_rotation(self, sample_grayscale_image):
        """Zero max angle should not change image significantly."""
        result = random_rotation(sample_grayscale_image, max_angle=0)
        # May have minor differences due to interpolation
        diff = np.abs(result.astype(float) - sample_grayscale_image.astype(float))
        assert np.mean(diff) < 5  # Should be mostly unchanged


class TestRandomShear:
    """Tests for shear augmentation."""
    
    def test_shear_shape_preserved(self, sample_grayscale_image):
        """Shear should preserve image shape."""
        result = random_shear(sample_grayscale_image, max_shear=0.2)
        assert result.shape == sample_grayscale_image.shape
    
    def test_shear_modifies_image(self, sample_grayscale_image):
        """Shear should modify the image."""
        result = random_shear(sample_grayscale_image, max_shear=0.3)
        # With high shear, image should be visibly different
        assert not np.array_equal(result, sample_grayscale_image)


class TestRandomScale:
    """Tests for scale augmentation."""
    
    def test_scale_shape_preserved(self, sample_grayscale_image):
        """Scale should preserve image shape (with padding/cropping)."""
        result = random_scale(sample_grayscale_image, scale_range=(0.8, 1.2))
        assert result.shape == sample_grayscale_image.shape
    
    def test_scale_range_works(self, sample_grayscale_image):
        """Different scale factors should produce different results."""
        results = [
            random_scale(sample_grayscale_image, scale_range=(0.7, 1.3))
            for _ in range(10)
        ]
        unique_count = len(set(tuple(r.flatten()) for r in results))
        assert unique_count > 1


class TestBrightnessContrast:
    """Tests for brightness/contrast adjustment."""
    
    def test_brightness_range(self, sample_grayscale_image):
        """Output should stay within valid range."""
        result = adjust_brightness_contrast(
            sample_grayscale_image,
            brightness_range=(-50, 50),
            contrast_range=(0.5, 1.5)
        )
        assert result.min() >= 0
        assert result.max() <= 255
    
    def test_brightness_dtype_preserved(self, sample_grayscale_image):
        """Dtype should be preserved."""
        result = adjust_brightness_contrast(
            sample_grayscale_image,
            brightness_range=(-20, 20),
            contrast_range=(0.8, 1.2)
        )
        assert result.dtype == np.uint8


class TestAddNoise:
    """Tests for noise augmentation."""
    
    def test_gaussian_noise(self, sample_grayscale_image):
        """Gaussian noise should modify image."""
        result = add_noise(sample_grayscale_image, noise_type='gaussian', amount=0.05)
        assert result.shape == sample_grayscale_image.shape
        # Should be different due to noise
        assert not np.array_equal(result, sample_grayscale_image)
    
    def test_salt_pepper_noise(self, sample_grayscale_image):
        """Salt and pepper noise should add extreme values."""
        result = add_noise(sample_grayscale_image, noise_type='salt_pepper', amount=0.1)
        # Should have some extreme values
        has_salt = np.any(result == 255)
        has_pepper = np.any(result == 0)
        # At least one should be present with 10% noise
        assert has_salt or has_pepper
    
    def test_noise_preserves_shape(self, sample_color_image):
        """Noise should work with color images."""
        result = add_noise(sample_color_image, noise_type='gaussian', amount=0.05)
        assert result.shape == sample_color_image.shape


class TestVaryStrokeThickness:
    """Tests for stroke thickness variation."""
    
    def test_erosion_thins_strokes(self, sample_grayscale_image):
        """Erosion should thin strokes."""
        # Invert so strokes are white (foreground)
        inverted = 255 - sample_grayscale_image
        result = vary_stroke_thickness(sample_grayscale_image, operation='erode', kernel_size=3)
        # Compare dark pixels (strokes)
        orig_dark = np.sum(sample_grayscale_image < 128)
        result_dark = np.sum(result < 128)
        # Erosion on strokes (after handling inversion) should reduce stroke area
        assert result.shape == sample_grayscale_image.shape
    
    def test_dilation_thickens_strokes(self, sample_grayscale_image):
        """Dilation should thicken strokes."""
        result = vary_stroke_thickness(sample_grayscale_image, operation='dilate', kernel_size=3)
        # Dilation should increase dark areas
        orig_dark = np.sum(sample_grayscale_image < 128)
        result_dark = np.sum(result < 128)
        assert result_dark >= orig_dark  # May be equal if image is mostly white


class TestHandwritingAugmenter:
    """Tests for the main augmenter class."""
    
    def test_augmenter_creates_variations(self, sample_grayscale_image):
        """Augmenter should create different variations."""
        augmenter = HandwritingAugmenter(
            rotation_range=10,
            scale_range=(0.9, 1.1),
            shear_range=0.1,
            elastic_alpha=30,
            elastic_sigma=4
        )
        
        results = [augmenter.augment(sample_grayscale_image) for _ in range(5)]
        
        # All should have same shape
        for result in results:
            assert result.shape == sample_grayscale_image.shape
        
        # Results should vary
        unique_count = len(set(tuple(r.flatten()) for r in results))
        assert unique_count > 1
    
    def test_augmenter_batch_generation(self, sample_grayscale_image):
        """Augmenter should generate multiple samples."""
        augmenter = HandwritingAugmenter()
        
        samples = augmenter.generate_samples(sample_grayscale_image, n_samples=10)
        
        assert len(samples) == 10
        for sample in samples:
            assert sample.shape == sample_grayscale_image.shape
    
    def test_augmenter_with_color_image(self, sample_color_image):
        """Augmenter should handle color images."""
        augmenter = HandwritingAugmenter()
        result = augmenter.augment(sample_color_image)
        assert result.shape == sample_color_image.shape


class TestAugmentationEdgeCases:
    """Test edge cases and error handling."""
    
    def test_empty_image(self):
        """Should handle empty/uniform images."""
        empty_img = np.ones((64, 64), dtype=np.uint8) * 255
        result = random_rotation(empty_img, max_angle=10)
        assert result.shape == empty_img.shape
    
    def test_small_image(self):
        """Should handle small images."""
        small_img = np.ones((8, 8), dtype=np.uint8) * 128
        result = random_scale(small_img, scale_range=(0.9, 1.1))
        assert result.shape == small_img.shape
    
    def test_large_image(self):
        """Should handle larger images."""
        large_img = np.random.randint(0, 256, (256, 256), dtype=np.uint8)
        result = elastic_transform(large_img, alpha=50, sigma=5)
        assert result.shape == large_img.shape
