"""
Text to Handwriting Generator

Generates handwritten text images from ASCII text using a user's handwriting samples.

Author: Aron Darius-Ioan
"""

import os
import random
from pathlib import Path
from typing import List, Optional, Tuple, Dict

import cv2
import numpy as np

from .config import BACKEND_ROOT, RAW_DATA_DIR
from .dataset_generator import normalize_label


# Character to label mapping (reverse of what frontend sends)
CHAR_TO_LABEL = {
    # Lowercase letters
    **{chr(c): chr(c) for c in range(ord('a'), ord('z') + 1)},
    # Uppercase letters  
    **{chr(c): f"{chr(c)}_upper" for c in range(ord('A'), ord('Z') + 1)},
    # Digits
    **{str(d): str(d) for d in range(10)},
    # Special characters
    '!': 'exclamation',
    '"': 'quote',
    "'": 'quote',
    '#': 'hashtag',
    '$': 'dollar',
    '@': 'at',
    '%': 'percent',
    '*': 'asterisk',
    '/': 'slash',
    '+': 'plus',
    '-': 'dash',
    '.': 'period',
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
}


class HandwritingGenerator:
    """Generate handwritten text from ASCII using user's samples."""
    
    def __init__(
        self,
        username: str,
        samples_dir: Optional[Path] = None,
        char_height: int = 64,
        line_spacing: float = 1.5,
        char_spacing: float = 0.1,
        word_spacing: float = 0.5,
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
        
        if not self.user_dir.exists():
            raise FileNotFoundError(f"No samples found for user: {username}")
        
        self._load_samples()
    
    def _load_samples(self):
        """Load all character samples into cache."""
        for char_dir in self.user_dir.iterdir():
            if not char_dir.is_dir():
                continue
            
            label = char_dir.name
            images = []
            
            for img_file in char_dir.glob("*.png"):
                img = cv2.imread(str(img_file), cv2.IMREAD_UNCHANGED)
                if img is not None:
                    images.append(img)
            
            if images:
                self._char_cache[label] = images
    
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
        
        label = CHAR_TO_LABEL.get(char)
        if not label:
            return None
        
        # Try normalized label
        normalized = normalize_label(label)
        
        if normalized in self._char_cache:
            images = self._char_cache[normalized]
            return random.choice(images).copy()
        
        # Try original label
        if label in self._char_cache:
            images = self._char_cache[label]
            return random.choice(images).copy()
        
        return None
    
    def _resize_char(self, img: np.ndarray) -> np.ndarray:
        """Resize character to target height while maintaining aspect ratio."""
        h, w = img.shape[:2]
        scale = self.char_height / h
        new_w = int(w * scale)
        return cv2.resize(img, (new_w, self.char_height), interpolation=cv2.INTER_LANCZOS4)
    
    def _apply_variation(self, img: np.ndarray) -> np.ndarray:
        """Apply random variations to make text look more natural."""
        if self.variation <= 0:
            return img
        
        h, w = img.shape[:2]
        
        # Random slight rotation
        angle = random.uniform(-3, 3) * self.variation
        center = (w // 2, h // 2)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        img = cv2.warpAffine(img, rotation_matrix, (w, h), 
                            borderMode=cv2.BORDER_CONSTANT, 
                            borderValue=255)
        
        # Random vertical offset
        offset_y = int(random.uniform(-5, 5) * self.variation)
        translation_matrix = np.float32([[1, 0, 0], [0, 1, offset_y]])
        img = cv2.warpAffine(img, translation_matrix, (w, h),
                            borderMode=cv2.BORDER_CONSTANT,
                            borderValue=255)
        
        return img
    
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
        avg_char_width = self.char_height * 0.7  # Approximate
        
        for char in text:
            if char == ' ':
                # Create space
                space_width = int(avg_char_width * self.word_spacing)
                space = np.full((self.char_height, space_width), 255, dtype=np.uint8)
                char_images.append(space)
            elif char == '\t':
                # Create tab (4 spaces)
                tab_width = int(avg_char_width * self.word_spacing * 4)
                tab = np.full((self.char_height, tab_width), 255, dtype=np.uint8)
                char_images.append(tab)
            else:
                img = self.get_char_image(char)
                if img is not None:
                    # Convert to grayscale if needed
                    if len(img.shape) == 3:
                        img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                    
                    # Resize and apply variation
                    img = self._resize_char(img)
                    img = self._apply_variation(img)
                    char_images.append(img)
                else:
                    # Unknown character - use placeholder
                    placeholder = np.full((self.char_height, int(avg_char_width)), 
                                         240, dtype=np.uint8)
                    char_images.append(placeholder)
        
        if not char_images:
            return np.full((self.char_height, 10), 255, dtype=np.uint8)
        
        # Add spacing between characters
        spacing = int(avg_char_width * self.char_spacing)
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
        padding: int = 20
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
        lines = text.split('\n')
        line_images = []
        
        for line in lines:
            if not line.strip():
                # Empty line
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
        
        # Add padding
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
        for char, label in CHAR_TO_LABEL.items():
            normalized = normalize_label(label)
            if normalized in self._char_cache or label in self._char_cache:
                chars.append(char)
        return sorted(chars)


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
