"""
Inference Module for Handwriting Recognition

Provides easy-to-use functions for making predictions with trained models.

Features:
- Load trained models
- Predict single characters
- Predict from image files or arrays
- Batch prediction
- Confidence scores and top-k predictions

Author: HandwritingML Contributors
"""

import os
import json
import cv2
import numpy as np
import tensorflow as tf
from pathlib import Path
from typing import List, Tuple, Optional, Union, Dict, Any


# =============================================================================
# HANDWRITING RECOGNIZER CLASS
# =============================================================================

class HandwritingRecognizer:
    """
    Handwriting character recognizer using trained CNN model.
    
    Example:
        recognizer = HandwritingRecognizer('models/checkpoints/best_model.keras')
        
        # Predict single character
        char = recognizer.predict('path/to/image.png')
        
        # Get confidence scores
        results = recognizer.predict_with_confidence(image, top_k=5)
        for char, confidence in results:
            print(f"{char}: {confidence:.2%}")
        
        # Batch prediction
        chars = recognizer.predict_batch([img1, img2, img3])
    """
    
    def __init__(
        self,
        model_path: str,
        labels_path: Optional[str] = None,
        image_size: Tuple[int, int] = (64, 64),
        grayscale: bool = True
    ):
        """
        Initialize the recognizer with a trained model.
        
        Args:
            model_path: Path to saved Keras model (.keras or .h5)
            labels_path: Path to labels JSON file (auto-detected if None)
            image_size: Expected input image size
            grayscale: Whether model expects grayscale input
        """
        self.model_path = Path(model_path)
        self.image_size = image_size
        self.grayscale = grayscale
        self.channels = 1 if grayscale else 3
        
        # Load model
        print(f"Loading model from: {self.model_path}")
        self.model = tf.keras.models.load_model(str(self.model_path))
        self.num_classes = self.model.output_shape[-1]
        print(f"Model loaded: {self.num_classes} classes")
        
        # Load label mapping
        self.label_to_idx, self.idx_to_label = self._load_labels(labels_path)
    
    def _load_labels(
        self,
        labels_path: Optional[str]
    ) -> Tuple[Dict[str, int], Dict[int, str]]:
        """Load label mappings from JSON file."""
        # Try to find labels file
        if labels_path is None:
            # Look in same directory as model
            possible_paths = [
                self.model_path.parent / 'labels.json',
                self.model_path.parent / 'label_mapping.json',
                self.model_path.parent.parent / 'labels.json',
            ]
            for path in possible_paths:
                if path.exists():
                    labels_path = str(path)
                    break
        
        if labels_path and Path(labels_path).exists():
            with open(labels_path, 'r') as f:
                data = json.load(f)
            
            label_to_idx = data.get('label_to_idx', {})
            idx_to_label = {int(k): v for k, v in data.get('idx_to_label', {}).items()}
            
            print(f"Loaded {len(label_to_idx)} labels from {labels_path}")
            return label_to_idx, idx_to_label
        
        # Generate default mapping
        print("Warning: No labels file found, using default mapping")
        idx_to_label = {i: str(i) for i in range(self.num_classes)}
        label_to_idx = {str(i): i for i in range(self.num_classes)}
        return label_to_idx, idx_to_label
    
    def preprocess(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess an image for model input.
        
        Args:
            image: Input image (any size, color or grayscale)
            
        Returns:
            Preprocessed image ready for prediction
        """
        # Convert to grayscale if needed
        if self.grayscale:
            if len(image.shape) == 3 and image.shape[2] == 3:
                image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            elif len(image.shape) == 3 and image.shape[2] == 4:
                image = cv2.cvtColor(image, cv2.COLOR_BGRA2GRAY)
        else:
            if len(image.shape) == 2:
                image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
            elif image.shape[2] == 4:
                image = cv2.cvtColor(image, cv2.COLOR_BGRA2RGB)
        
        # Resize to expected size
        if image.shape[:2] != self.image_size:
            image = cv2.resize(image, self.image_size, interpolation=cv2.INTER_AREA)
        
        # Add channel dimension for grayscale
        if self.grayscale and len(image.shape) == 2:
            image = np.expand_dims(image, axis=-1)
        
        # Normalize to [0, 1]
        image = image.astype(np.float32) / 255.0
        
        return image
    
    def predict(
        self,
        image: Union[str, np.ndarray]
    ) -> str:
        """
        Predict the character in an image.
        
        Args:
            image: Image path or numpy array
            
        Returns:
            Predicted character label
        """
        # Load image if path
        if isinstance(image, str):
            image = cv2.imread(image, cv2.IMREAD_UNCHANGED)
            if image is None:
                raise ValueError(f"Could not load image: {image}")
        
        # Preprocess
        processed = self.preprocess(image)
        
        # Add batch dimension
        batch = np.expand_dims(processed, axis=0)
        
        # Predict
        predictions = self.model.predict(batch, verbose=0)[0]
        predicted_idx = int(np.argmax(predictions))
        
        return self.idx_to_label.get(predicted_idx, str(predicted_idx))
    
    def predict_with_confidence(
        self,
        image: Union[str, np.ndarray],
        top_k: int = 5
    ) -> List[Tuple[str, float]]:
        """
        Predict with confidence scores for top-k classes.
        
        Args:
            image: Image path or numpy array
            top_k: Number of top predictions to return
            
        Returns:
            List of (label, confidence) tuples, sorted by confidence
        """
        # Load image if path
        if isinstance(image, str):
            image = cv2.imread(image, cv2.IMREAD_UNCHANGED)
            if image is None:
                raise ValueError(f"Could not load image: {image}")
        
        # Preprocess
        processed = self.preprocess(image)
        batch = np.expand_dims(processed, axis=0)
        
        # Predict
        predictions = self.model.predict(batch, verbose=0)[0]
        
        # Get top-k indices
        top_indices = np.argsort(predictions)[-top_k:][::-1]
        
        results = []
        for idx in top_indices:
            label = self.idx_to_label.get(int(idx), str(idx))
            confidence = float(predictions[idx])
            results.append((label, confidence))
        
        return results
    
    def predict_batch(
        self,
        images: List[Union[str, np.ndarray]]
    ) -> List[str]:
        """
        Predict characters for a batch of images.
        
        Args:
            images: List of image paths or numpy arrays
            
        Returns:
            List of predicted character labels
        """
        # Preprocess all images
        processed = []
        for img in images:
            if isinstance(img, str):
                img = cv2.imread(img, cv2.IMREAD_UNCHANGED)
            processed.append(self.preprocess(img))
        
        batch = np.array(processed)
        
        # Predict
        predictions = self.model.predict(batch, verbose=0)
        predicted_indices = np.argmax(predictions, axis=1)
        
        return [
            self.idx_to_label.get(int(idx), str(idx))
            for idx in predicted_indices
        ]
    
    def get_all_labels(self) -> List[str]:
        """Get list of all possible labels."""
        return list(self.label_to_idx.keys())


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def load_recognizer(
    model_dir: str,
    model_name: str = 'best_model.keras'
) -> HandwritingRecognizer:
    """
    Load a recognizer from a training output directory.
    
    Args:
        model_dir: Path to training output directory
        model_name: Name of model file
        
    Returns:
        HandwritingRecognizer instance
    """
    model_path = Path(model_dir) / model_name
    labels_path = Path(model_dir) / 'labels.json'
    
    return HandwritingRecognizer(
        model_path=str(model_path),
        labels_path=str(labels_path) if labels_path.exists() else None
    )


def predict_single(
    model_path: str,
    image_path: str
) -> str:
    """
    Quick prediction for a single image.
    
    Args:
        model_path: Path to model file
        image_path: Path to image file
        
    Returns:
        Predicted character
    """
    recognizer = HandwritingRecognizer(model_path)
    return recognizer.predict(image_path)


# =============================================================================
# TEXT RECOGNITION (Multiple Characters)
# =============================================================================

def segment_characters(
    image: np.ndarray,
    min_width: int = 5,
    min_height: int = 10,
    padding: int = 2
) -> List[Tuple[np.ndarray, Tuple[int, int, int, int]]]:
    """
    Segment individual characters from a line of text.
    
    Args:
        image: Input image (grayscale or color)
        min_width: Minimum character width
        min_height: Minimum character height
        padding: Padding around each character
        
    Returns:
        List of (character_image, bounding_box) tuples
    """
    # Convert to grayscale
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()
    
    # Threshold to binary
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    
    # Find contours
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Extract character regions
    characters = []
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        
        if w >= min_width and h >= min_height:
            # Add padding
            x1 = max(0, x - padding)
            y1 = max(0, y - padding)
            x2 = min(image.shape[1], x + w + padding)
            y2 = min(image.shape[0], y + h + padding)
            
            char_img = image[y1:y2, x1:x2]
            characters.append((char_img, (x, y, w, h)))
    
    # Sort by x-coordinate (left to right)
    characters.sort(key=lambda c: c[1][0])
    
    return characters


def recognize_text_line(
    recognizer: HandwritingRecognizer,
    line_image: np.ndarray
) -> str:
    """
    Recognize text from a line image.
    
    Args:
        recognizer: HandwritingRecognizer instance
        line_image: Image containing a line of text
        
    Returns:
        Recognized text string
    """
    # Segment characters
    characters = segment_characters(line_image)
    
    if not characters:
        return ""
    
    # Extract character images
    char_images = [char_img for char_img, _ in characters]
    
    # Recognize all characters
    predictions = recognizer.predict_batch(char_images)
    
    return ''.join(predictions)


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Handwriting inference')
    parser.add_argument(
        '--model', '-m',
        type=str,
        required=True,
        help='Path to trained model'
    )
    parser.add_argument(
        '--image', '-i',
        type=str,
        required=True,
        help='Path to image file'
    )
    parser.add_argument(
        '--top-k', '-k',
        type=int,
        default=5,
        help='Number of top predictions to show'
    )
    
    args = parser.parse_args()
    
    # Load recognizer
    recognizer = HandwritingRecognizer(args.model)
    
    # Predict
    print(f"\nImage: {args.image}")
    print("-" * 40)
    
    results = recognizer.predict_with_confidence(args.image, top_k=args.top_k)
    
    print("Predictions:")
    for rank, (label, confidence) in enumerate(results, 1):
        print(f"  {rank}. {label}: {confidence:.2%}")
    
    print(f"\nTop prediction: {results[0][0]}")
