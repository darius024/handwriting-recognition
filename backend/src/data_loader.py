"""
Data Loading Utilities for Handwriting Recognition

This module provides functions for loading, preprocessing, and
creating datasets from handwriting sample images.
"""

import os
from typing import Tuple, List, Optional

import cv2
import numpy as np
import tensorflow as tf
from sklearn.model_selection import train_test_split


# Default image dimensions
DEFAULT_IMAGE_SIZE = (64, 64)


def load_image(image_path: str, target_size: Tuple[int, int] = DEFAULT_IMAGE_SIZE) -> np.ndarray:
    """
    Load and preprocess a single image.
    
    Args:
        image_path: Path to the image file
        target_size: Target (width, height) for resizing
        
    Returns:
        Preprocessed image as numpy array normalized to [0, 1]
    """
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError(f"Could not load image: {image_path}")
    
    image = cv2.resize(image, target_size, interpolation=cv2.INTER_LANCZOS4)
    image = image.astype('float32') / 255.0
    
    return image


def load_dataset_from_directory(
    data_path: str,
    target_size: Tuple[int, int] = DEFAULT_IMAGE_SIZE,
    valid_extensions: Tuple[str, ...] = ('.png', '.jpg', '.jpeg')
) -> Tuple[np.ndarray, np.ndarray, List[str]]:
    """
    Load all images from a directory structure organized by class labels.
    
    Expected structure:
        data_path/
            class_a/
                image1.png
                image2.png
            class_b/
                image1.png
                ...
    
    Args:
        data_path: Root directory containing class subdirectories
        target_size: Target (width, height) for resizing
        valid_extensions: Tuple of valid image file extensions
        
    Returns:
        Tuple of (images, labels, class_names)
        - images: numpy array of shape (N, H, W, C)
        - labels: numpy array of integer labels
        - class_names: list of class name strings
    """
    images = []
    labels = []
    class_names = sorted([
        d for d in os.listdir(data_path) 
        if os.path.isdir(os.path.join(data_path, d))
    ])
    
    class_to_idx = {name: idx for idx, name in enumerate(class_names)}
    
    for class_name in class_names:
        class_dir = os.path.join(data_path, class_name)
        
        for image_file in os.listdir(class_dir):
            if not image_file.lower().endswith(valid_extensions):
                continue
                
            image_path = os.path.join(class_dir, image_file)
            
            try:
                image = load_image(image_path, target_size)
                images.append(image)
                labels.append(class_to_idx[class_name])
            except Exception as e:
                print(f"Warning: Could not load {image_path}: {e}")
    
    return np.array(images), np.array(labels), class_names


def create_train_val_test_split(
    images: np.ndarray,
    labels: np.ndarray,
    val_split: float = 0.15,
    test_split: float = 0.15,
    random_state: int = 42
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Split dataset into training, validation, and test sets.
    
    Args:
        images: Array of images
        labels: Array of labels
        val_split: Fraction for validation set
        test_split: Fraction for test set
        random_state: Random seed for reproducibility
        
    Returns:
        Tuple of (x_train, x_val, x_test, y_train, y_val, y_test)
    """
    # First split: separate test set
    x_temp, x_test, y_temp, y_test = train_test_split(
        images, labels, 
        test_size=test_split, 
        random_state=random_state,
        stratify=labels
    )
    
    # Second split: separate validation from training
    val_fraction = val_split / (1 - test_split)
    x_train, x_val, y_train, y_val = train_test_split(
        x_temp, y_temp,
        test_size=val_fraction,
        random_state=random_state,
        stratify=y_temp
    )
    
    return x_train, x_val, x_test, y_train, y_val, y_test


def create_tf_dataset(
    images: np.ndarray,
    labels: np.ndarray,
    batch_size: int = 32,
    shuffle: bool = True,
    buffer_size: int = 1000
) -> tf.data.Dataset:
    """
    Create a TensorFlow Dataset from numpy arrays.
    
    Args:
        images: Array of images
        labels: Array of labels
        batch_size: Batch size for training
        shuffle: Whether to shuffle the dataset
        buffer_size: Buffer size for shuffling
        
    Returns:
        tf.data.Dataset object
    """
    dataset = tf.data.Dataset.from_tensor_slices((images, labels))
    
    if shuffle:
        dataset = dataset.shuffle(buffer_size=buffer_size)
    
    dataset = dataset.batch(batch_size).prefetch(tf.data.AUTOTUNE)
    
    return dataset


if __name__ == "__main__":
    # Example usage
    print("Data Loader Module")
    print(f"Default image size: {DEFAULT_IMAGE_SIZE}")
