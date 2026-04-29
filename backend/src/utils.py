"""
Utility Functions for Handwriting Recognition

This module provides helper functions used across the project.
"""

import os
from typing import List, Tuple, Optional

import cv2
import numpy as np


def ensure_directory(path: str) -> str:
    """
    Ensure a directory exists, creating it if necessary.
    
    Args:
        path: Directory path
        
    Returns:
        The path (for chaining)
    """
    os.makedirs(path, exist_ok=True)
    return path


def list_images(
    directory: str,
    extensions: Tuple[str, ...] = ('.png', '.jpg', '.jpeg')
) -> List[str]:
    """
    List all image files in a directory.
    
    Args:
        directory: Path to directory
        extensions: Valid image extensions
        
    Returns:
        List of image file paths
    """
    images = []
    for filename in os.listdir(directory):
        if filename.lower().endswith(extensions):
            images.append(os.path.join(directory, filename))
    return sorted(images)


def extract_characters_from_line(
    line_image: np.ndarray,
    min_width: int = 5,
    min_height: int = 10,
    padding: int = 0,
) -> List[Tuple[np.ndarray, Tuple[int, int, int, int]]]:
    """
    Extract individual character images from a line of text.

    Args:
        line_image: Image containing a line of text
        min_width: Minimum character width
        min_height: Minimum character height
        padding: Optional pixel padding to add around each cropped character.
            ``0`` (default) preserves the historic behaviour; the inference
            pipeline uses ``2`` to give the classifier a small margin.

    Returns:
        List of (character_image, bounding_box) tuples
    """
    # Convert to grayscale if needed
    if len(line_image.shape) == 3:
        gray = cv2.cvtColor(line_image, cv2.COLOR_BGR2GRAY)
    else:
        gray = line_image.copy()

    # Threshold to binary
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    # Find contours
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    image_height, image_width = line_image.shape[:2]

    # Extract character regions
    characters = []
    for contour in contours:
        x, y, width, height = cv2.boundingRect(contour)

        if width >= min_width and height >= min_height:
            x_start = max(0, x - padding) if padding else x
            y_start = max(0, y - padding) if padding else y
            x_end = min(image_width, x + width + padding) if padding else x + width
            y_end = min(image_height, y + height + padding) if padding else y + height
            char_img = line_image[y_start:y_end, x_start:x_end]
            characters.append((char_img, (x, y, width, height)))

    # Sort by x-coordinate (left to right)
    characters.sort(key=lambda character_entry: character_entry[1][0])

    return characters


def extract_lines_from_page(
    page_image: np.ndarray,
    min_height: int = 20
) -> List[Tuple[np.ndarray, Tuple[int, int, int, int]]]:
    """
    Extract lines of text from a page image.
    
    Args:
        page_image: Image containing text
        min_height: Minimum line height
        
    Returns:
        List of (line_image, bounding_box) tuples
    """
    # Convert to grayscale if needed
    if len(page_image.shape) == 3:
        gray = cv2.cvtColor(page_image, cv2.COLOR_BGR2GRAY)
    else:
        gray = page_image.copy()
    
    # Threshold
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    
    # Morphological operations to connect characters in lines
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (50, 1))
    dilated = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
    
    # Find contours (each contour is a line)
    contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Extract line regions
    lines = []
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        
        if h >= min_height:
            line_img = page_image[y:y+h, x:x+w]
            lines.append((line_img, (x, y, w, h)))
    
    # Sort by y-coordinate (top to bottom)
    lines.sort(key=lambda line_entry: line_entry[1][1])

    return lines


def pad_to_square(image: np.ndarray, fill_color: int = 255) -> np.ndarray:
    """
    Pad an image to make it square.
    
    Args:
        image: Input image
        fill_color: Color for padding (default white)
        
    Returns:
        Square padded image
    """
    h, w = image.shape[:2]
    size = max(h, w)
    
    if len(image.shape) == 3:
        padded = np.full((size, size, image.shape[2]), fill_color, dtype=image.dtype)
    else:
        padded = np.full((size, size), fill_color, dtype=image.dtype)
    
    # Center the original image
    y_offset = (size - h) // 2
    x_offset = (size - w) // 2
    padded[y_offset:y_offset+h, x_offset:x_offset+w] = image
    
    return padded


def visualize_predictions(
    image: np.ndarray,
    characters: List[Tuple[np.ndarray, Tuple[int, int, int, int]]],
    predictions: List[str],
    output_path: Optional[str] = None
) -> np.ndarray:
    """
    Visualize character predictions on an image.
    
    Args:
        image: Original image
        characters: List of (char_image, bbox) tuples
        predictions: List of predicted characters
        output_path: Optional path to save visualization
        
    Returns:
        Visualization image
    """
    vis = image.copy()
    
    for (_, bbox), pred in zip(characters, predictions):
        x, y, w, h = bbox
        
        # Draw bounding box
        cv2.rectangle(vis, (x, y), (x+w, y+h), (0, 255, 0), 2)
        
        # Draw prediction label
        cv2.putText(
            vis, pred, (x, y - 5),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1
        )
    
    if output_path:
        cv2.imwrite(output_path, vis)
    
    return vis


if __name__ == "__main__":
    print("Utility Module")
    print("Available functions:")
    print("  - ensure_directory")
    print("  - list_images")
    print("  - extract_characters_from_line")
    print("  - extract_lines_from_page")
    print("  - pad_to_square")
    print("  - visualize_predictions")
