"""
Text to Handwriting Generator

Generates handwritten text images from ASCII text using a user's handwriting samples.

Author: HandwritingML Contributors
"""

import os
import random
from pathlib import Path
from typing import List, Optional, Tuple, Dict

import cv2
import numpy as np

from .config import BACKEND_ROOT, RAW_DATA_DIR
from .dataset_generator import normalize_label


# Character to folder name mapping
# Maps typed characters to readable folder names used in the raw data directory
# These names match the labels used by CharacterInput.cs in the frontend
CHAR_TO_FOLDER = {
    # Lowercase letters - direct mapping
    **{chr(c): chr(c) for c in range(ord('a'), ord('z') + 1)},
    
    # Digits - direct mapping
    **{str(d): str(d) for d in range(10)},
    
    # Special characters - readable folder names
    '!': 'exclamation',
    '"': 'quote',
    "'": 'quote',
    '#': 'hashtag',
    '$': 'dollar',
    '@': 'at',
    '%': 'percent',
    '*': 'asterisk',
    '/': 'slash',
    '\\': 'slash',
    '+': 'plus',
    '-': 'dash',
    '.': 'period',
    ',': 'period',  # Use period for comma if not available
    ':': 'colon',
    ';': 'semicolon',
    '?': 'question',
    '<': 'less',
    '>': 'greater',
    '=': 'equals',
    '^': 'caret',
    '(': 'lparen',
    ')': 'rparen',
    '[': 'lbracket',
    ']': 'rbracket',
    '{': 'lbrace',
    '}': 'rbrace',
    '_': 'underscore',
}

# Alias for backwards compatibility with tests
CHAR_TO_LABEL = CHAR_TO_FOLDER


class HandwritingGenerator:
    """Generate handwritten text from ASCII using user's samples."""
    
    def __init__(
        self,
        username: str,
        samples_dir: Optional[Path] = None,
        char_height: int = 64,
        line_spacing: float = 1.5,
        char_spacing: float = 0.05,
        word_spacing: float = 0.4,
        variation: float = 0.1
    ):
        """
        Initialize the handwriting generator.
        
        Args:
            username: User whose handwriting to use
            samples_dir: Directory containing raw samples (default: data/raw)
            char_height: Target height for characters in pixels
            line_spacing: Spacing between lines as fraction of char_height
            char_spacing: Spacing between characters as fraction of char_width
            word_spacing: Spacing for spaces as fraction of char_width
            variation: Amount of random variation (0-1)
        """
        self.username = username
        self.samples_dir = samples_dir or RAW_DATA_DIR
        self.user_dir = self.samples_dir / username
        
        self.char_height = char_height
        self.line_spacing = line_spacing
        self.char_spacing = char_spacing
        self.word_spacing = word_spacing
        self.variation = variation
        
        # Cache loaded character images
        self._char_cache: Dict[str, List[np.ndarray]] = {}
        
        # Track average character width for spacing
        self._avg_char_width = char_height * 0.6
        
        if not self.user_dir.exists():
            raise FileNotFoundError(f"No samples found for user: {username}")
        
        self._load_samples()
    
    def _load_samples(self):
        """Load all character samples into cache."""
        total_width = 0
        total_count = 0
        
        for char_dir in self.user_dir.iterdir():
            if not char_dir.is_dir():
                continue
            
            folder_name = char_dir.name
            images = []
            
            for img_file in char_dir.glob("*.png"):
                img = cv2.imread(str(img_file), cv2.IMREAD_UNCHANGED)
                if img is not None:
                    images.append(img)
                    # Track dimensions for average width calculation
                    h, w = img.shape[:2]
                    if h > 0:
                        # Normalize width to target height
                        normalized_w = (w / h) * self.char_height
                        total_width += normalized_w
                        total_count += 1
            
            if images:
                # Store by folder name (which is the label)
                self._char_cache[folder_name] = images
        
        # Calculate average character width
        if total_count > 0:
            self._avg_char_width = total_width / total_count
    
    def get_char_image(self, char: str) -> Optional[np.ndarray]:
        """
        Get a character image for the given character.
        
        Args:
            char: Single character
            
        Returns:
            Character image or None if not found
        """
        if char == ' ':
            return None  # Space handled separately
        
        # Get folder name for this character
        folder_name = CHAR_TO_FOLDER.get(char)
        
        if folder_name and folder_name in self._char_cache:
            images = self._char_cache[folder_name]
            return random.choice(images).copy()
        
        # Try direct match with character (for letters/digits)
        if char in self._char_cache:
            images = self._char_cache[char]
            return random.choice(images).copy()
        
        # Try lowercase version for case-insensitive matching
        if char.lower() in self._char_cache:
            images = self._char_cache[char.lower()]
            return random.choice(images).copy()
        
        return None
    
    def _preprocess_image(self, img: np.ndarray) -> np.ndarray:
        """Preprocess an image to ensure consistent format."""
        # Convert to grayscale if needed
        if len(img.shape) == 3:
            if img.shape[2] == 4:  # RGBA
                # Use alpha channel to create proper grayscale
                alpha = img[:, :, 3] / 255.0
                gray = cv2.cvtColor(img[:, :, :3], cv2.COLOR_BGR2GRAY)
                # Where alpha is 0, set to white (255)
                gray = np.where(alpha > 0.5, gray, 255).astype(np.uint8)
                return gray
            else:
                return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        return img
    
    def _resize_char(self, img: np.ndarray) -> np.ndarray:
        """Resize character to target height while maintaining aspect ratio."""
        h, w = img.shape[:2]
        if h == 0:
            return img
        scale = self.char_height / h
        new_w = max(1, int(w * scale))
        return cv2.resize(img, (new_w, self.char_height), interpolation=cv2.INTER_LANCZOS4)
    
    def _apply_variation(self, img: np.ndarray) -> np.ndarray:
        """Apply random variations to make text look more natural."""
        if self.variation <= 0:
            return img
        
        h, w = img.shape[:2]
        if h == 0 or w == 0:
            return img
        
        # Random slight rotation (-3 to 3 degrees scaled by variation)
        angle = random.uniform(-3, 3) * self.variation
        center = (w // 2, h // 2)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        img = cv2.warpAffine(img, rotation_matrix, (w, h), 
                            borderMode=cv2.BORDER_CONSTANT, 
                            borderValue=255)
        
        # Random vertical offset for baseline variation
        offset_y = int(random.uniform(-4, 4) * self.variation)
        if offset_y != 0:
            translation_matrix = np.float32([[1, 0, 0], [0, 1, offset_y]])
            img = cv2.warpAffine(img, translation_matrix, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=255)
        
        # Random slight horizontal shift for natural spacing variation
        offset_x = int(random.uniform(-2, 2) * self.variation)
        if offset_x != 0:
            translation_matrix = np.float32([[1, 0, offset_x], [0, 1, 0]])
            img = cv2.warpAffine(img, translation_matrix, (w, h),
                                borderMode=cv2.BORDER_CONSTANT,
                                borderValue=255)
        
        return img
    
    def _trim_whitespace(self, img: np.ndarray) -> np.ndarray:
        """Trim excess whitespace from character image."""
        # Find non-white pixels
        if len(img.shape) == 2:
            mask = img < 250
        else:
            mask = np.any(img < 250, axis=2)
        
        # Find bounding box
        coords = np.column_stack(np.where(mask))
        if len(coords) == 0:
            return img
        
        y0, x0 = coords.min(axis=0)
        y1, x1 = coords.max(axis=0) + 1
        
        # Add small padding
        pad = 2
        y0 = max(0, y0 - pad)
        x0 = max(0, x0 - pad)
        y1 = min(img.shape[0], y1 + pad)
        x1 = min(img.shape[1], x1 + pad)
        
        return img[y0:y1, x0:x1]
    
    def generate_line(self, text: str) -> np.ndarray:
        """
        Generate a single line of handwritten text.
        
        Args:
            text: Text to render
            
        Returns:
            Image of handwritten text line
        """
        if not text:
            return np.full((self.char_height, 10), 255, dtype=np.uint8)
        
        char_images = []
        
        for char in text:
            if char == ' ':
                # Create space
                space_width = int(self._avg_char_width * self.word_spacing)
                space = np.full((self.char_height, max(1, space_width)), 255, dtype=np.uint8)
                char_images.append(space)
            elif char == '\t':
                # Create tab (4 spaces)
                tab_width = int(self._avg_char_width * self.word_spacing * 4)
                tab = np.full((self.char_height, max(1, tab_width)), 255, dtype=np.uint8)
                char_images.append(tab)
            else:
                img = self.get_char_image(char)
                if img is not None:
                    # Preprocess, trim, resize and apply variation
                    img = self._preprocess_image(img)
                    img = self._trim_whitespace(img)
                    img = self._resize_char(img)
                    img = self._apply_variation(img)
                    char_images.append(img)
                else:
                    # Unknown character - create small placeholder
                    placeholder_width = int(self._avg_char_width * 0.3)
                    placeholder = np.full((self.char_height, max(1, placeholder_width)), 
                                         250, dtype=np.uint8)
                    char_images.append(placeholder)
        
        if not char_images:
            return np.full((self.char_height, 10), 255, dtype=np.uint8)
        
        # Add spacing between characters (tight spacing for natural look)
        spacing = max(1, int(self._avg_char_width * self.char_spacing))
        spacer = np.full((self.char_height, spacing), 255, dtype=np.uint8)
        
        result_parts = []
        for i, img in enumerate(char_images):
            result_parts.append(img)
            if i < len(char_images) - 1:
                result_parts.append(spacer)
        
        # Concatenate horizontally
        return np.concatenate(result_parts, axis=1)
    
    def generate(
        self,
        text: str,
        max_width: Optional[int] = None,
        background_color: int = 255,
        padding: int = 30
    ) -> np.ndarray:
        """
        Generate handwritten text image from ASCII text.
        
        Args:
            text: Multi-line text to render
            max_width: Maximum width before wrapping (None for no wrap)
            background_color: Background color (0-255)
            padding: Padding around the text
            
        Returns:
            Image of handwritten text
        """
        # Split into lines
        lines = text.split('\n')
        line_images = []
        
        for line in lines:
            if not line.strip():
                # Empty line - create half-height spacer
                empty = np.full(
                    (int(self.char_height * 0.5), 10), 
                    background_color, 
                    dtype=np.uint8
                )
                line_images.append(empty)
            else:
                line_img = self.generate_line(line)
                line_images.append(line_img)
        
        if not line_images:
            return np.full((100, 100), background_color, dtype=np.uint8)
        
        # Find maximum width
        max_line_width = max(img.shape[1] for img in line_images)
        
        # Calculate line spacing in pixels
        line_gap = int(self.char_height * (self.line_spacing - 1))
        
        # Pad all lines to same width and add spacing
        padded_lines = []
        for i, img in enumerate(line_images):
            h, w = img.shape[:2]
            
            # Pad to max width
            if w < max_line_width:
                padding_right = np.full(
                    (h, max_line_width - w), 
                    background_color, 
                    dtype=np.uint8
                )
                img = np.concatenate([img, padding_right], axis=1)
            
            padded_lines.append(img)
            
            # Add line spacing (except after last line)
            if i < len(line_images) - 1:
                spacer = np.full(
                    (line_gap, max_line_width), 
                    background_color, 
                    dtype=np.uint8
                )
                padded_lines.append(spacer)
        
        # Concatenate vertically
        result = np.concatenate(padded_lines, axis=0)
        
        # Add padding around the result
        if padding > 0:
            result = cv2.copyMakeBorder(
                result,
                padding, padding, padding, padding,
                cv2.BORDER_CONSTANT,
                value=background_color
            )
        
        return result
    
    @property
    def available_characters(self) -> List[str]:
        """Get list of characters available for this user."""
        chars = []
        
        for char, folder_name in CHAR_TO_FOLDER.items():
            if folder_name in self._char_cache:
                chars.append(char)
        
        # Also include direct folder matches (single letters/digits)
        for folder_name in self._char_cache.keys():
            if len(folder_name) == 1 and folder_name not in chars:
                chars.append(folder_name)
        
        return sorted(set(chars))


def generate_handwriting(
    text: str,
    username: str,
    char_height: int = 64,
    line_spacing: float = 1.5,
    variation: float = 0.1
) -> np.ndarray:
    """
    Convenience function to generate handwriting from text.
    
    Args:
        text: Text to convert
        username: User whose handwriting to use
        char_height: Character height in pixels
        line_spacing: Line spacing multiplier
        variation: Natural variation amount (0-1)
        
    Returns:
        Handwritten text image
    """
    generator = HandwritingGenerator(
        username=username,
        char_height=char_height,
        line_spacing=line_spacing,
        variation=variation
    )
    return generator.generate(text)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Generate handwritten text from ASCII")
    parser.add_argument("text", help="Text to convert")
    parser.add_argument("-u", "--username", required=True, help="User profile")
    parser.add_argument("-o", "--output", default="output.png", help="Output file")
    parser.add_argument("--height", type=int, default=64, help="Character height")
    parser.add_argument("--variation", type=float, default=0.1, help="Variation amount")
    
    args = parser.parse_args()
    
    try:
        result = generate_handwriting(
            args.text,
            args.username,
            char_height=args.height,
            variation=args.variation
        )
        cv2.imwrite(args.output, result)
        print(f"Generated: {args.output}")
    except FileNotFoundError as e:
        print(f"Error: {e}")
