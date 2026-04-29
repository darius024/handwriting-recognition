"""
Handwriting-Specific Data Augmentation

This module provides image augmentation functions specifically designed for 
handwriting recognition. The augmentations simulate natural variations in 
handwriting while preserving character legibility.

Key augmentations for handwriting:
- Rotation (slight angles to simulate writing tilt)
- Shearing (simulates slant variations in handwriting)
- Elastic deformation (simulates natural stroke variations)
- Stroke thickness variation (erosion/dilation)
- Translation (position shifts)
- Scaling (size variations)
- Noise and blur (simulates paper/scan quality)

IMPORTANT: We do NOT use horizontal/vertical flips as they would change
the meaning of characters (e.g., 'b' would become 'd').

Author: HandwritingML Contributors
"""

import cv2
import numpy as np
from dataclasses import dataclass, field, asdict
from scipy.ndimage import map_coordinates, gaussian_filter
from typing import Tuple, List, Optional, Dict, Any
import random


# =============================================================================
# GEOMETRIC TRANSFORMATIONS
# =============================================================================

def random_rotation(
    image: np.ndarray,
    angle_range: Tuple[float, float] = (-15, 15),
    background_color: int = 255
) -> np.ndarray:
    """
    Apply random rotation to simulate natural writing angle variations.
    
    Handwriting naturally varies in angle by ±10-15 degrees. Larger rotations
    would make characters appear unnatural.
    
    Args:
        image: Input image (grayscale or BGR)
        angle_range: (min_angle, max_angle) in degrees
        background_color: Fill color for background (255=white, 0=black)
        
    Returns:
        Rotated image with same dimensions
    """
    angle = np.random.uniform(angle_range[0], angle_range[1])
    h, w = image.shape[:2]
    center = (w // 2, h // 2)
    
    rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
    
    # Determine border value based on image channels
    if len(image.shape) == 3:
        border_value = (background_color,) * image.shape[2]
    else:
        border_value = background_color
    
    rotated = cv2.warpAffine(
        image, rotation_matrix, (w, h),
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=border_value
    )
    return rotated


def random_shear(
    image: np.ndarray,
    shear_range: Tuple[float, float] = (-0.3, 0.3),
    background_color: int = 255
) -> np.ndarray:
    """
    Apply random shearing to simulate handwriting slant.
    
    Shearing mimics the natural slant in italic or cursive handwriting.
    Values between -0.3 and 0.3 produce natural-looking results.
    
    Args:
        image: Input image
        shear_range: (min_shear, max_shear) - shear factor
        background_color: Fill color for background
        
    Returns:
        Sheared image
    """
    shear_x = np.random.uniform(shear_range[0], shear_range[1])
    shear_y = np.random.uniform(shear_range[0] * 0.3, shear_range[1] * 0.3)  # Less vertical shear
    
    h, w = image.shape[:2]
    
    # Shear transformation matrix
    shear_matrix = np.array([
        [1, shear_x, -shear_x * h / 2],
        [shear_y, 1, -shear_y * w / 2]
    ], dtype=np.float32)
    
    if len(image.shape) == 3:
        border_value = (background_color,) * image.shape[2]
    else:
        border_value = background_color
    
    sheared = cv2.warpAffine(
        image, shear_matrix, (w, h),
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=border_value
    )
    return sheared


def random_scale(
    image: np.ndarray,
    scale_range: Tuple[float, float] = (0.8, 1.2)
) -> np.ndarray:
    """
    Apply random scaling to simulate size variations in handwriting.
    
    Args:
        image: Input image
        scale_range: (min_scale, max_scale) scaling factors
        
    Returns:
        Scaled image (may have different dimensions)
    """
    scale_x = np.random.uniform(scale_range[0], scale_range[1])
    scale_y = np.random.uniform(scale_range[0], scale_range[1])
    
    scaled = cv2.resize(
        image, None,
        fx=scale_x, fy=scale_y,
        interpolation=cv2.INTER_LINEAR
    )
    return scaled


def random_translation(
    image: np.ndarray,
    translate_range: Tuple[float, float] = (-0.1, 0.1),
    background_color: int = 255
) -> np.ndarray:
    """
    Apply random translation to shift character position.
    
    Simulates variations in where characters are positioned within the bounding box.
    
    Args:
        image: Input image
        translate_range: Translation as fraction of image dimensions
        background_color: Fill color for background
        
    Returns:
        Translated image
    """
    h, w = image.shape[:2]
    translation_x = np.random.uniform(translate_range[0], translate_range[1]) * w
    translation_y = np.random.uniform(translate_range[0], translate_range[1]) * h
    
    translation_matrix = np.array([
        [1, 0, translation_x],
        [0, 1, translation_y]
    ], dtype=np.float32)
    
    if len(image.shape) == 3:
        border_value = (background_color,) * image.shape[2]
    else:
        border_value = background_color
    
    translated = cv2.warpAffine(
        image, translation_matrix, (w, h),
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=border_value
    )
    return translated


def random_perspective(
    image: np.ndarray,
    distortion_scale: float = 0.1,
    background_color: int = 255
) -> np.ndarray:
    """
    Apply random perspective transformation.
    
    Simulates viewing angle variations (e.g., photographing paper at an angle).
    
    Args:
        image: Input image
        distortion_scale: Amount of perspective distortion (0-1)
        background_color: Fill color for background
        
    Returns:
        Perspective-transformed image
    """
    h, w = image.shape[:2]
    
    # Define source points (corners)
    src_points = np.array([
        [0, 0],
        [w - 1, 0],
        [w - 1, h - 1],
        [0, h - 1]
    ], dtype=np.float32)
    
    # Add random offsets to create destination points
    offsets = np.random.uniform(-distortion_scale, distortion_scale, (4, 2))
    offsets[:, 0] *= w
    offsets[:, 1] *= h
    dst_points = (src_points + offsets).astype(np.float32)
    
    # Compute perspective transform
    matrix = cv2.getPerspectiveTransform(src_points, dst_points)
    
    if len(image.shape) == 3:
        border_value = (background_color,) * image.shape[2]
    else:
        border_value = background_color
    
    warped = cv2.warpPerspective(
        image, matrix, (w, h),
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=border_value
    )
    return warped


# =============================================================================
# ELASTIC DEFORMATION (Key for handwriting!)
# =============================================================================

def elastic_transform(
    image: np.ndarray,
    alpha: float = 30,
    sigma: float = 4,
    random_state: Optional[np.random.RandomState] = None
) -> np.ndarray:
    """
    Apply elastic deformation to simulate natural handwriting variations.
    
    This is one of the most important augmentations for handwriting because
    it mimics the natural variability in how people draw strokes.
    
    Based on: Simard et al., "Best Practices for Convolutional Neural Networks 
    Applied to Visual Document Analysis" (2003)
    
    Args:
        image: Input image (grayscale or BGR)
        alpha: Scaling factor for displacement (higher = more deformation)
        sigma: Smoothing factor (higher = smoother deformation)
        random_state: Random state for reproducibility
        
    Returns:
        Elastically deformed image
    """
    if random_state is None:
        random_state = np.random.RandomState(None)
    
    shape = image.shape[:2]
    
    # Generate random displacement fields
    dx = random_state.rand(*shape) * 2 - 1
    dy = random_state.rand(*shape) * 2 - 1
    
    # Smooth the displacement fields
    dx = gaussian_filter(dx, sigma) * alpha
    dy = gaussian_filter(dy, sigma) * alpha
    
    # Create coordinate grids
    x, y = np.meshgrid(np.arange(shape[1]), np.arange(shape[0]))
    
    # Apply displacements
    indices_x = np.clip(x + dx, 0, shape[1] - 1).astype(np.float32)
    indices_y = np.clip(y + dy, 0, shape[0] - 1).astype(np.float32)
    
    # Remap the image
    if len(image.shape) == 3:
        result = np.zeros_like(image)
        for c in range(image.shape[2]):
            result[:, :, c] = cv2.remap(
                image[:, :, c],
                indices_x, indices_y,
                interpolation=cv2.INTER_LINEAR,
                borderMode=cv2.BORDER_REFLECT
            )
    else:
        result = cv2.remap(
            image,
            indices_x, indices_y,
            interpolation=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_REFLECT
        )
    
    return result


# =============================================================================
# STROKE THICKNESS VARIATION (Morphological operations)
# =============================================================================

def random_erosion(
    image: np.ndarray,
    kernel_size_range: Tuple[int, int] = (1, 3),
    iterations: int = 1
) -> np.ndarray:
    """
    Apply random erosion to thin strokes.
    
    Simulates writing with a thinner pen or lighter pressure.
    
    Args:
        image: Input image (should be grayscale or binary)
        kernel_size_range: Range of kernel sizes
        iterations: Number of erosion iterations
        
    Returns:
        Eroded image (thinner strokes)
    """
    kernel_size = random.randint(kernel_size_range[0], kernel_size_range[1])
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
    
    eroded = cv2.erode(image, kernel, iterations=iterations)
    return eroded


def random_dilation(
    image: np.ndarray,
    kernel_size_range: Tuple[int, int] = (1, 3),
    iterations: int = 1
) -> np.ndarray:
    """
    Apply random dilation to thicken strokes.
    
    Simulates writing with a thicker pen or heavier pressure.
    
    Args:
        image: Input image
        kernel_size_range: Range of kernel sizes
        iterations: Number of dilation iterations
        
    Returns:
        Dilated image (thicker strokes)
    """
    kernel_size = random.randint(kernel_size_range[0], kernel_size_range[1])
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
    
    dilated = cv2.dilate(image, kernel, iterations=iterations)
    return dilated


def random_stroke_thickness(
    image: np.ndarray,
    thickness_range: Tuple[float, float] = (-1, 1)
) -> np.ndarray:
    """
    Randomly modify stroke thickness using morphological operations.
    
    Negative values = thinner strokes (erosion)
    Positive values = thicker strokes (dilation)
    
    Args:
        image: Input image
        thickness_range: Range of thickness modification
        
    Returns:
        Image with modified stroke thickness
    """
    thickness = np.random.uniform(thickness_range[0], thickness_range[1])
    
    if abs(thickness) < 0.3:
        return image  # No significant change
    
    kernel_size = max(1, int(abs(thickness)) + 1)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
    
    if thickness < 0:
        return cv2.erode(image, kernel, iterations=1)
    else:
        return cv2.dilate(image, kernel, iterations=1)


# =============================================================================
# NOISE AND BLUR (Paper/scan quality simulation)
# =============================================================================

def add_gaussian_noise(
    image: np.ndarray,
    mean: float = 0,
    std_range: Tuple[float, float] = (5, 25)
) -> np.ndarray:
    """
    Add Gaussian noise to simulate paper texture or scan noise.
    
    Args:
        image: Input image (0-255 range)
        mean: Mean of noise distribution
        std_range: Range of standard deviations
        
    Returns:
        Noisy image
    """
    std = np.random.uniform(std_range[0], std_range[1])
    noise = np.random.normal(mean, std, image.shape)
    noisy = np.clip(image.astype(np.float32) + noise, 0, 255).astype(np.uint8)
    return noisy


def add_salt_pepper_noise(
    image: np.ndarray,
    density: float = 0.01
) -> np.ndarray:
    """
    Add salt and pepper noise to simulate dust or paper defects.
    
    Args:
        image: Input image
        density: Fraction of pixels affected (0-1)
        
    Returns:
        Noisy image
    """
    noisy = image.copy()
    
    # Salt (white pixels)
    num_salt = int(density * image.size / 2)
    coords = [np.random.randint(0, dim - 1, num_salt) for dim in image.shape[:2]]
    noisy[coords[0], coords[1]] = 255
    
    # Pepper (black pixels)
    num_pepper = int(density * image.size / 2)
    coords = [np.random.randint(0, dim - 1, num_pepper) for dim in image.shape[:2]]
    noisy[coords[0], coords[1]] = 0
    
    return noisy


def random_blur(
    image: np.ndarray,
    blur_range: Tuple[int, int] = (1, 3)
) -> np.ndarray:
    """
    Apply random Gaussian blur to simulate focus variations.
    
    Args:
        image: Input image
        blur_range: Range of kernel sizes (must be odd)
        
    Returns:
        Blurred image
    """
    kernel_size = random.randint(blur_range[0], blur_range[1])
    # Gaussian kernels must be odd-sized; round up when needed.
    if kernel_size % 2 == 0:
        kernel_size += 1
    
    if kernel_size <= 1:
        return image
    
    blurred = cv2.GaussianBlur(image, (kernel_size, kernel_size), 0)
    return blurred


# =============================================================================
# BRIGHTNESS AND CONTRAST
# =============================================================================

def random_brightness(
    image: np.ndarray,
    brightness_range: Tuple[float, float] = (-50, 50)
) -> np.ndarray:
    """
    Apply random brightness adjustment.
    
    Args:
        image: Input image
        brightness_range: Range of brightness delta
        
    Returns:
        Brightness-adjusted image
    """
    delta = np.random.uniform(brightness_range[0], brightness_range[1])
    adjusted = np.clip(image.astype(np.float32) + delta, 0, 255).astype(np.uint8)
    return adjusted


def random_contrast(
    image: np.ndarray,
    contrast_range: Tuple[float, float] = (0.7, 1.3)
) -> np.ndarray:
    """
    Apply random contrast adjustment.
    
    Args:
        image: Input image
        contrast_range: Range of contrast multipliers
        
    Returns:
        Contrast-adjusted image
    """
    factor = np.random.uniform(contrast_range[0], contrast_range[1])
    mean = np.mean(image)
    adjusted = np.clip((image.astype(np.float32) - mean) * factor + mean, 0, 255)
    return adjusted.astype(np.uint8)


def invert_colors(image: np.ndarray) -> np.ndarray:
    """
    Invert image colors (black on white ↔ white on black).
    
    Useful for training on both dark and light backgrounds.
    
    Args:
        image: Input image
        
    Returns:
        Color-inverted image
    """
    return 255 - image


# =============================================================================
# IMAGE PREPROCESSING UTILITIES
# =============================================================================

def ensure_grayscale(image: np.ndarray) -> np.ndarray:
    """Convert image to grayscale if it's color."""
    if len(image.shape) == 3:
        return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    return image


def ensure_rgb(image: np.ndarray) -> np.ndarray:
    """Convert image to RGB if it's grayscale."""
    if len(image.shape) == 2:
        return cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
    if image.shape[2] == 4:
        return cv2.cvtColor(image, cv2.COLOR_BGRA2RGB)
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)


def center_and_pad(
    image: np.ndarray,
    target_size: Tuple[int, int],
    background_color: int = 255
) -> np.ndarray:
    """
    Center the character and pad to target size while preserving aspect ratio.
    
    Args:
        image: Input image
        target_size: (width, height) of output
        background_color: Background fill color
        
    Returns:
        Centered and padded image
    """
    h, w = image.shape[:2]
    target_w, target_h = target_size
    
    # Calculate scaling to fit in target while preserving aspect ratio
    scale = min(target_w / w, target_h / h) * 0.9  # 90% to leave margin
    
    new_w = int(w * scale)
    new_h = int(h * scale)
    
    # Resize
    resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
    
    # Create canvas
    if len(image.shape) == 3:
        canvas = np.full((target_h, target_w, image.shape[2]), background_color, dtype=np.uint8)
    else:
        canvas = np.full((target_h, target_w), background_color, dtype=np.uint8)
    
    # Center the resized image
    x_offset = (target_w - new_w) // 2
    y_offset = (target_h - new_h) // 2
    
    canvas[y_offset:y_offset + new_h, x_offset:x_offset + new_w] = resized
    
    return canvas


def binarize(
    image: np.ndarray,
    method: str = 'otsu',
    invert: bool = False
) -> np.ndarray:
    """
    Binarize the image using various thresholding methods.
    
    Args:
        image: Input image (grayscale)
        method: 'otsu', 'adaptive', or 'simple'
        invert: Whether to invert the result
        
    Returns:
        Binary image
    """
    gray = ensure_grayscale(image)
    
    if method == 'otsu':
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    elif method == 'adaptive':
        binary = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 11, 2
        )
    else:  # simple
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
    
    if invert:
        binary = 255 - binary
    
    return binary


# =============================================================================
# COMBINED AUGMENTATION PIPELINE
# =============================================================================

@dataclass
class AugmentationConfig:
    """Bundle of tunable parameters for :class:`HandwritingAugmenter`.

    Grouping the parameters into a dataclass keeps call sites readable and
    makes it trivial to serialise/deserialise an augmentation policy. The
    defaults match the long-standing keyword defaults of
    :class:`HandwritingAugmenter` so existing callers remain behaviour-
    compatible.
    """

    target_size: Tuple[int, int] = (64, 64)
    rotation_range: Tuple[float, float] = (-15.0, 15.0)
    shear_range: Tuple[float, float] = (-0.2, 0.2)
    scale_range: Tuple[float, float] = (0.85, 1.15)
    translate_range: Tuple[float, float] = (-0.1, 0.1)
    elastic_alpha: float = 25.0
    elastic_sigma: float = 4.0
    p_rotation: float = 0.7
    p_shear: float = 0.5
    p_scale: float = 0.5
    p_translate: float = 0.4
    p_elastic: float = 0.6
    p_thickness: float = 0.4
    p_noise: float = 0.3
    p_blur: float = 0.2
    p_brightness: float = 0.3
    p_contrast: float = 0.3
    p_invert: float = 0.0
    background_color: int = 255

    def to_dict(self) -> Dict[str, Any]:
        """Return a plain ``dict`` view of the config."""
        return asdict(self)


class HandwritingAugmenter:
    """
    Complete augmentation pipeline for handwriting images.
    
    This class combines multiple augmentation techniques with configurable
    probabilities and parameters to generate diverse training samples.
    
    Example:
        augmenter = HandwritingAugmenter()
        augmented = augmenter.augment(image)
        
        # Generate multiple augmented versions
        samples = augmenter.generate_samples(image, num_samples=100)
    """
    
    def __init__(
        self,
        config: Optional["AugmentationConfig"] = None,
        *,
        target_size: Optional[Tuple[int, int]] = None,
        rotation_range: Optional[Tuple[float, float]] = None,
        shear_range: Optional[Tuple[float, float]] = None,
        scale_range: Optional[Tuple[float, float]] = None,
        translate_range: Optional[Tuple[float, float]] = None,
        elastic_alpha: Optional[float] = None,
        elastic_sigma: Optional[float] = None,
        p_rotation: Optional[float] = None,
        p_shear: Optional[float] = None,
        p_scale: Optional[float] = None,
        p_translate: Optional[float] = None,
        p_elastic: Optional[float] = None,
        p_thickness: Optional[float] = None,
        p_noise: Optional[float] = None,
        p_blur: Optional[float] = None,
        p_brightness: Optional[float] = None,
        p_contrast: Optional[float] = None,
        p_invert: Optional[float] = None,
        background_color: Optional[int] = None,
    ):
        """Initialise the augmenter.

        The augmenter accepts either a fully-formed
        :class:`AugmentationConfig` (preferred) or any subset of the legacy
        keyword arguments. When both are supplied, keyword arguments win
        and override the corresponding fields on the config.

        Args:
            config: Optional :class:`AugmentationConfig` instance. When
                ``None`` (the default), a fresh config with default values
                is created and then patched with whichever keyword
                arguments were supplied.
            target_size: Output image size (width, height).
            rotation_range: Rotation angle range in degrees.
            shear_range: Shearing factor range.
            scale_range: Scaling factor range.
            translate_range: Translation range as fraction of image size.
            elastic_alpha: Elastic deformation intensity.
            elastic_sigma: Elastic deformation smoothness.
            p_rotation, p_shear, p_scale, p_translate, p_elastic,
            p_thickness, p_noise, p_blur, p_brightness, p_contrast,
            p_invert: Probability of applying each augmentation (0-1).
            background_color: Background fill color (255=white, 0=black).
        """
        effective_config = config if config is not None else AugmentationConfig()
        # Apply any keyword overrides on top of the config so the legacy
        # kwargs API keeps working exactly as before.
        overrides = {
            'target_size': target_size,
            'rotation_range': rotation_range,
            'shear_range': shear_range,
            'scale_range': scale_range,
            'translate_range': translate_range,
            'elastic_alpha': elastic_alpha,
            'elastic_sigma': elastic_sigma,
            'p_rotation': p_rotation,
            'p_shear': p_shear,
            'p_scale': p_scale,
            'p_translate': p_translate,
            'p_elastic': p_elastic,
            'p_thickness': p_thickness,
            'p_noise': p_noise,
            'p_blur': p_blur,
            'p_brightness': p_brightness,
            'p_contrast': p_contrast,
            'p_invert': p_invert,
            'background_color': background_color,
        }
        for name, value in overrides.items():
            if value is not None:
                setattr(effective_config, name, value)

        self.config = effective_config

        # Mirror config fields onto the instance so the rest of the class
        # (and any external code that read ``augmenter.p_rotation`` etc.)
        # keeps working unchanged.
        self.target_size = effective_config.target_size
        self.rotation_range = effective_config.rotation_range
        self.shear_range = effective_config.shear_range
        self.scale_range = effective_config.scale_range
        self.translate_range = effective_config.translate_range
        self.elastic_alpha = effective_config.elastic_alpha
        self.elastic_sigma = effective_config.elastic_sigma
        self.background_color = effective_config.background_color

        self.p_rotation = effective_config.p_rotation
        self.p_shear = effective_config.p_shear
        self.p_scale = effective_config.p_scale
        self.p_translate = effective_config.p_translate
        self.p_elastic = effective_config.p_elastic
        self.p_thickness = effective_config.p_thickness
        self.p_noise = effective_config.p_noise
        self.p_blur = effective_config.p_blur
        self.p_brightness = effective_config.p_brightness
        self.p_contrast = effective_config.p_contrast
        self.p_invert = effective_config.p_invert
    
    def augment(self, image: np.ndarray) -> np.ndarray:
        """
        Apply random augmentations to a single image.
        
        Args:
            image: Input image
            
        Returns:
            Augmented image with target size
        """
        aug = image.copy()
        
        # Geometric transformations (order matters!)
        if random.random() < self.p_rotation:
            aug = random_rotation(aug, self.rotation_range, self.background_color)
        
        if random.random() < self.p_shear:
            aug = random_shear(aug, self.shear_range, self.background_color)
        
        if random.random() < self.p_scale:
            aug = random_scale(aug, self.scale_range)
        
        if random.random() < self.p_translate:
            aug = random_translation(aug, self.translate_range, self.background_color)
        
        # Elastic deformation (very important for handwriting!)
        if random.random() < self.p_elastic:
            aug = elastic_transform(aug, self.elastic_alpha, self.elastic_sigma)
        
        # Stroke thickness variation
        if random.random() < self.p_thickness:
            aug = random_stroke_thickness(aug, (-1, 1))
        
        # Center and resize to target size
        aug = center_and_pad(aug, self.target_size, self.background_color)
        
        # Noise and blur (applied after resizing)
        if random.random() < self.p_noise:
            if random.random() < 0.7:
                aug = add_gaussian_noise(aug, std_range=(5, 15))
            else:
                aug = add_salt_pepper_noise(aug, density=0.005)
        
        if random.random() < self.p_blur:
            aug = random_blur(aug, (1, 2))
        
        # Brightness and contrast
        if random.random() < self.p_brightness:
            aug = random_brightness(aug, (-30, 30))
        
        if random.random() < self.p_contrast:
            aug = random_contrast(aug, (0.8, 1.2))
        
        # Color inversion (rare, for training on both backgrounds)
        if random.random() < self.p_invert:
            aug = invert_colors(aug)
        
        return aug
    
    def generate_samples(
        self,
        image: np.ndarray,
        num_samples: int = 100,
        include_original: bool = True
    ) -> List[np.ndarray]:
        """
        Generate multiple augmented versions of a single image.
        
        Args:
            image: Original image
            num_samples: Total number of samples to generate
            include_original: Whether to include the original (unaugmented)
            
        Returns:
            List of augmented images
        """
        samples = []
        
        # Include original (centered and resized)
        if include_original:
            original = center_and_pad(image, self.target_size, self.background_color)
            samples.append(original)
            num_samples -= 1
        
        # Generate augmented samples
        for _ in range(num_samples):
            aug = self.augment(image)
            samples.append(aug)
        
        return samples
    
    def get_config(self) -> Dict[str, Any]:
        """Get current configuration as dictionary."""
        return {
            'target_size': self.target_size,
            'rotation_range': self.rotation_range,
            'shear_range': self.shear_range,
            'scale_range': self.scale_range,
            'translate_range': self.translate_range,
            'elastic_alpha': self.elastic_alpha,
            'elastic_sigma': self.elastic_sigma,
            'p_rotation': self.p_rotation,
            'p_shear': self.p_shear,
            'p_scale': self.p_scale,
            'p_translate': self.p_translate,
            'p_elastic': self.p_elastic,
            'p_thickness': self.p_thickness,
            'p_noise': self.p_noise,
            'p_blur': self.p_blur,
            'p_brightness': self.p_brightness,
            'p_contrast': self.p_contrast,
            'p_invert': self.p_invert,
        }


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def augment_image(
    image: np.ndarray,
    target_size: Tuple[int, int] = (64, 64),
    **kwargs
) -> np.ndarray:
    """
    Convenience function to augment a single image.
    
    Args:
        image: Input image
        target_size: Output size
        **kwargs: Additional arguments for HandwritingAugmenter
        
    Returns:
        Augmented image
    """
    augmenter = HandwritingAugmenter(target_size=target_size, **kwargs)
    return augmenter.augment(image)


def generate_augmented_samples(
    image: np.ndarray,
    num_samples: int = 100,
    target_size: Tuple[int, int] = (64, 64),
    **kwargs
) -> List[np.ndarray]:
    """
    Convenience function to generate multiple augmented samples.
    
    Args:
        image: Original image
        num_samples: Number of samples to generate
        target_size: Output size
        **kwargs: Additional arguments for HandwritingAugmenter
        
    Returns:
        List of augmented images
    """
    augmenter = HandwritingAugmenter(target_size=target_size, **kwargs)
    return augmenter.generate_samples(image, num_samples)


# =============================================================================
# MAIN (DEMO)
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("HANDWRITING AUGMENTATION MODULE")
    print("=" * 60)
    print()
    print("Available Augmentations:")
    print("-" * 40)
    print("Geometric:")
    print("  • random_rotation     - Simulate writing angle variations")
    print("  • random_shear        - Simulate handwriting slant")
    print("  • random_scale        - Size variations")
    print("  • random_translation  - Position shifts")
    print("  • random_perspective  - Viewing angle variations")
    print()
    print("Elastic:")
    print("  • elastic_transform   - Natural stroke variations (KEY!)")
    print()
    print("Morphological:")
    print("  • random_erosion      - Thinner strokes")
    print("  • random_dilation     - Thicker strokes")
    print("  • random_stroke_thickness - Combined")
    print()
    print("Noise/Blur:")
    print("  • add_gaussian_noise  - Paper/scan noise")
    print("  • add_salt_pepper_noise - Dust/defects")
    print("  • random_blur         - Focus variations")
    print()
    print("Brightness/Contrast:")
    print("  • random_brightness   - Lighting variations")
    print("  • random_contrast     - Contrast variations")
    print("  • invert_colors       - Swap foreground/background")
    print()
    print("Classes:")
    print("  • HandwritingAugmenter - Complete augmentation pipeline")
    print()
    print("Example Usage:")
    print("-" * 40)
    print("  from augmentation import HandwritingAugmenter")
    print("  ")
    print("  augmenter = HandwritingAugmenter(target_size=(64, 64))")
    print("  samples = augmenter.generate_samples(image, num_samples=100)")
