"""
Inference Module for Handwriting Recognition

This module provides functions for making predictions with
the trained handwriting recognition model.
"""

import os
from typing import List, Tuple, Optional, Union

import cv2
import numpy as np
import tensorflow as tf


class HandwritingRecognizer:
    """
    Handwriting recognition inference class.
    
    This class loads a trained model and provides methods for
    predicting characters from handwriting images.
    """
    
    def __init__(
        self,
        model_path: str,
        class_names_path: Optional[str] = None,
        input_size: Tuple[int, int] = (64, 64)
    ):
        """
        Initialize the recognizer.
        
        Args:
            model_path: Path to the trained Keras model
            class_names_path: Path to class names mapping file
            input_size: Expected input size (width, height)
        """
        self.input_size = input_size
        self.model = tf.keras.models.load_model(model_path)
        
        # Load class names if provided
        if class_names_path and os.path.exists(class_names_path):
            self.class_names = self._load_class_names(class_names_path)
        else:
            # Default class names
            self.class_names = (
                list("abcdefghijklmnopqrstuvwxyz") +
                list("ABCDEFGHIJKLMNOPQRSTUVWXYZ") +
                list("0123456789") +
                list("!\"#$@%*/+-.:;?<>=^()[]{}\\")
            )
    
    def _load_class_names(self, path: str) -> List[str]:
        """Load class names from a mapping file."""
        class_names = []
        with open(path, 'r') as f:
            for line in f:
                parts = line.strip().split('\t')
                if len(parts) >= 2:
                    class_names.append(parts[1])
        return class_names
    
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess an image for model input.
        
        Args:
            image: Input image (BGR or grayscale)
            
        Returns:
            Preprocessed image ready for prediction
        """
        # Convert grayscale to BGR if needed
        if len(image.shape) == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        
        # Resize to expected input size
        image = cv2.resize(image, self.input_size, interpolation=cv2.INTER_LANCZOS4)
        
        # Normalize to [0, 1]
        image = image.astype('float32') / 255.0
        
        return image
    
    def predict_single(
        self,
        image: np.ndarray,
        return_probabilities: bool = False
    ) -> Union[str, Tuple[str, np.ndarray]]:
        """
        Predict the character in a single image.
        
        Args:
            image: Input image (can be path string or numpy array)
            return_probabilities: Whether to return probability distribution
            
        Returns:
            Predicted character (and optionally probabilities)
        """
        if isinstance(image, str):
            image = cv2.imread(image)
        
        # Preprocess
        processed = self.preprocess_image(image)
        
        # Add batch dimension
        batch = np.expand_dims(processed, axis=0)
        
        # Predict
        probabilities = self.model.predict(batch, verbose=0)[0]
        predicted_idx = np.argmax(probabilities)
        predicted_char = self.class_names[predicted_idx]
        
        if return_probabilities:
            return predicted_char, probabilities
        return predicted_char
    
    def predict_batch(
        self,
        images: List[np.ndarray]
    ) -> List[str]:
        """
        Predict characters for a batch of images.
        
        Args:
            images: List of input images
            
        Returns:
            List of predicted characters
        """
        # Preprocess all images
        processed = [self.preprocess_image(img) for img in images]
        batch = np.array(processed)
        
        # Predict
        probabilities = self.model.predict(batch, verbose=0)
        predicted_indices = np.argmax(probabilities, axis=1)
        
        return [self.class_names[idx] for idx in predicted_indices]
    
    def predict_with_confidence(
        self,
        image: np.ndarray,
        top_k: int = 5
    ) -> List[Tuple[str, float]]:
        """
        Predict with top-k confidence scores.
        
        Args:
            image: Input image
            top_k: Number of top predictions to return
            
        Returns:
            List of (character, confidence) tuples
        """
        _, probabilities = self.predict_single(image, return_probabilities=True)
        
        # Get top-k indices
        top_indices = np.argsort(probabilities)[-top_k:][::-1]
        
        results = [
            (self.class_names[idx], float(probabilities[idx]))
            for idx in top_indices
        ]
        
        return results


def recognize_text_from_characters(
    recognizer: HandwritingRecognizer,
    character_images: List[np.ndarray]
) -> str:
    """
    Recognize text from a sequence of character images.
    
    Args:
        recognizer: HandwritingRecognizer instance
        character_images: List of character images in reading order
        
    Returns:
        Recognized text string
    """
    characters = recognizer.predict_batch(character_images)
    return "".join(characters)


if __name__ == "__main__":
    print("Inference Module")
    print("Usage:")
    print("  recognizer = HandwritingRecognizer('path/to/model.keras')")
    print("  character = recognizer.predict_single(image)")
    print("  text = recognizer.predict_batch([img1, img2, ...])")
