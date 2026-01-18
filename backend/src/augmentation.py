"""
Data Augmentation for Handwriting Recognition

This module provides image augmentation functions to increase
the diversity of training data and improve model generalization.
"""

import cv2
import numpy as np
from typing import Tuple, Optional


def random_scale(
    image: np.ndarray,
    scale_range: Tuple[float, float] = (0.8, 1.2)
) -> np.ndarray:
    """
    Apply random scaling to an image.
    
    Args:
        image: Input image as numpy array
        scale_range: (min_scale, max_scale) tuple
        
    Returns:
        Scaled image
    """
    scale_factor = np.random.uniform(scale_range[0], scale_range[1])
    scaled = cv2.resize(
        image, None, 
        fx=scale_factor, 
        fy=scale_factor, 
        interpolation=cv2.INTER_LANCZOS4
    )
    return scaled


def random_rotation(
    image: np.ndarray,
    angle_range: Tuple[float, float] = (-15, 15)
) -> np.ndarray:
    """
    Apply random rotation to an image.
    
    Args:
        image: Input image as numpy array
        angle_range: (min_angle, max_angle) in degrees
        
    Returns:
        Rotated image
    """
    angle = np.random.uniform(angle_range[0], angle_range[1])
    h, w = image.shape[:2]
    center = (w // 2, h // 2)
    
    rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
    rotated = cv2.warpAffine(
        image, rotation_matrix, (w, h),
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(255, 255, 255)  # White background
    )
    return rotated


def random_color_transform(image: np.ndarray) -> np.ndarray:
    """
    Apply random color space transformation.
    
    Args:
        image: Input BGR image
        
    Returns:
        Color-transformed image (may be different number of channels)
    """
    transform_type = np.random.randint(0, 5)
    
    if transform_type == 0:
        # Keep original
        return image
    elif transform_type == 1:
        # Convert to grayscale (3 channels)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    elif transform_type == 2:
        # BGR to RGB
        return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    elif transform_type == 3:
        # Invert colors
        return 255 - image
    else:
        # Adjust brightness
        factor = np.random.uniform(0.7, 1.3)
        adjusted = np.clip(image * factor, 0, 255).astype(np.uint8)
        return adjusted


def random_noise(
    image: np.ndarray,
    noise_level: float = 0.02
) -> np.ndarray:
    """
    Add random Gaussian noise to image.
    
    Args:
        image: Input image (normalized to 0-1 or 0-255)
        noise_level: Standard deviation of noise
        
    Returns:
        Noisy image
    """
    is_normalized = image.max() <= 1.0
    
    if not is_normalized:
        image = image.astype(np.float32) / 255.0
    
    noise = np.random.normal(0, noise_level, image.shape)
    noisy = np.clip(image + noise, 0, 1)
    
    if not is_normalized:
        noisy = (noisy * 255).astype(np.uint8)
    
    return noisy


def augment_image(
    image: np.ndarray,
    target_size: Tuple[int, int] = (64, 64),
    apply_scale: bool = True,
    apply_rotation: bool = True,
    apply_color: bool = True,
    apply_noise: bool = False
) -> np.ndarray:
    """
    Apply a combination of augmentations to an image.
    
    Args:
        image: Input image
        target_size: Output size (width, height)
        apply_scale: Whether to apply random scaling
        apply_rotation: Whether to apply random rotation
        apply_color: Whether to apply color transformation
        apply_noise: Whether to add noise
        
    Returns:
        Augmented and resized image
    """
    augmented = image.copy()
    
    if apply_scale:
        augmented = random_scale(augmented, (0.8, 1.2))
    
    if apply_rotation:
        augmented = random_rotation(augmented, (-10, 10))
    
    if apply_color:
        augmented = random_color_transform(augmented)
    
    # Resize to target size
    augmented = cv2.resize(augmented, target_size, interpolation=cv2.INTER_LANCZOS4)
    
    if apply_noise:
        augmented = random_noise(augmented)
    
    return augmented


def generate_augmented_samples(
    image: np.ndarray,
    num_samples: int = 25,
    target_size: Tuple[int, int] = (64, 64)
) -> list:
    """
    Generate multiple augmented versions of a single image.
    
    Args:
        image: Original image
        num_samples: Number of augmented samples to generate
        target_size: Output size for all samples
        
    Returns:
        List of augmented images
    """
    samples = []
    
    for _ in range(num_samples):
        augmented = augment_image(image, target_size)
        samples.append(augmented)
    
    return samples


if __name__ == "__main__":
    print("Augmentation Module")
    print("Available functions: random_scale, random_rotation, random_color_transform")
    print("                     random_noise, augment_image, generate_augmented_samples")
