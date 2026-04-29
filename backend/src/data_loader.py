"""
Data Loading Utilities for Handwriting Recognition

This module provides efficient data loading for training the handwriting
recognition model. It supports:

- Loading from generated datasets (train/val/test splits)
- TensorFlow Dataset API for efficient batching
- On-the-fly preprocessing
- Class weight calculation for imbalanced data

Author: HandwritingML Contributors
"""

import os
import json
import cv2
import numpy as np
import tensorflow as tf
from pathlib import Path
from typing import Tuple, Dict, List, Optional, Any
from collections import Counter


# =============================================================================
# CONFIGURATION
# =============================================================================

DEFAULT_IMAGE_SIZE = (64, 64)
DEFAULT_BATCH_SIZE = 32
AUTOTUNE = tf.data.AUTOTUNE


# =============================================================================
# DATASET LOADING
# =============================================================================

class HandwritingDataset:
    """
    Dataset loader for handwriting recognition.
    
    Loads data from a generated dataset directory with train/val/test splits.
    
    Example:
        dataset = HandwritingDataset('data/processed/my_dataset')
        train_ds = dataset.get_train_dataset(batch_size=32)
        val_ds = dataset.get_val_dataset(batch_size=32)
    """
    
    def __init__(
        self,
        dataset_dir: str,
        image_size: Tuple[int, int] = DEFAULT_IMAGE_SIZE,
        grayscale: bool = True,
        normalize: bool = True
    ):
        """
        Initialize the dataset loader.
        
        Args:
            dataset_dir: Path to dataset directory (containing train/val/test)
            image_size: Target image size (height, width)
            grayscale: Load images as grayscale
            normalize: Normalize pixel values to [0, 1]
        """
        self.dataset_dir = Path(dataset_dir)
        self.image_size = image_size
        self.grayscale = grayscale
        self.normalize = normalize
        
        # Load metadata
        self.metadata = self._load_metadata()
        self.label_to_idx = self.metadata.get('label_to_idx', {})
        self.idx_to_label = {v: k for k, v in self.label_to_idx.items()}
        self.num_classes = len(self.label_to_idx)
        
        # Determine input channels
        self.channels = 1 if grayscale else 3
        self.input_shape = (*image_size, self.channels)
    
    def _load_metadata(self) -> Dict[str, Any]:
        """Load dataset metadata from JSON file."""
        metadata_path = self.dataset_dir / 'metadata.json'
        
        if metadata_path.exists():
            with open(metadata_path, 'r') as f:
                return json.load(f)
        
        # Infer metadata if file doesn't exist
        return self._infer_metadata()
    
    def _infer_metadata(self) -> Dict[str, Any]:
        """Infer metadata by scanning dataset directory."""
        metadata = {'label_to_idx': {}, 'classes': {}}
        
        train_dir = self.dataset_dir / 'train'
        if train_dir.exists():
            labels = sorted([d.name for d in train_dir.iterdir() if d.is_dir()])
            metadata['label_to_idx'] = {label: idx for idx, label in enumerate(labels)}
        
        return metadata
    
    def _get_file_paths_and_labels(
        self,
        split: str
    ) -> Tuple[List[str], List[int]]:
        """
        Get all file paths and labels for a split.
        
        Args:
            split: 'train', 'val', or 'test'
            
        Returns:
            Tuple of (file_paths, labels)
        """
        split_dir = self.dataset_dir / split
        
        if not split_dir.exists():
            raise FileNotFoundError(f"Split directory not found: {split_dir}")
        
        file_paths = []
        labels = []
        
        for label_dir in split_dir.iterdir():
            if not label_dir.is_dir():
                continue
            
            label = label_dir.name
            label_idx = self.label_to_idx.get(label)
            
            if label_idx is None:
                print(f"Warning: Unknown label '{label}', skipping")
                continue
            
            for img_file in label_dir.glob('*.png'):
                file_paths.append(str(img_file))
                labels.append(label_idx)
        
        return file_paths, labels
    
    def _load_and_preprocess_image(self, path: str) -> np.ndarray:
        """
        Load and preprocess a single image.
        
        Args:
            path: Path to image file
            
        Returns:
            Preprocessed image array
        """
        # Load image
        if self.grayscale:
            image = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
        else:
            image = cv2.imread(path, cv2.IMREAD_COLOR)
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Resize if needed
        if image.shape[:2] != self.image_size:
            image = cv2.resize(image, self.image_size, interpolation=cv2.INTER_AREA)
        
        # Add channel dimension for grayscale
        if self.grayscale:
            image = np.expand_dims(image, axis=-1)
        
        # Normalize
        if self.normalize:
            image = image.astype(np.float32) / 255.0
        
        return image
    
    def _create_tf_dataset(
        self,
        file_paths: List[str],
        labels: List[int],
        batch_size: int,
        shuffle: bool = True,
        augment: bool = False,
        cache: bool = True
    ) -> tf.data.Dataset:
        """
        Create a TensorFlow Dataset from file paths and labels.
        
        Args:
            file_paths: List of image file paths
            labels: List of integer labels
            batch_size: Batch size
            shuffle: Shuffle data
            augment: Apply on-the-fly augmentation
            cache: Cache dataset in memory
            
        Returns:
            tf.data.Dataset
        """
        # Create dataset from paths and labels
        path_dataset = tf.data.Dataset.from_tensor_slices(file_paths)
        label_dataset = tf.data.Dataset.from_tensor_slices(labels)
        
        # Load images
        def load_image(path):
            # Use numpy function for loading
            image = tf.numpy_function(
                self._load_and_preprocess_image,
                [path],
                tf.float32
            )
            image.set_shape(self.input_shape)
            return image
        
        image_dataset = path_dataset.map(load_image, num_parallel_calls=AUTOTUNE)
        
        # One-hot encode labels
        def encode_label(label):
            return tf.one_hot(label, self.num_classes)
        
        label_dataset = label_dataset.map(encode_label, num_parallel_calls=AUTOTUNE)
        
        # Zip images and labels
        dataset = tf.data.Dataset.zip((image_dataset, label_dataset))
        
        # Cache
        if cache:
            dataset = dataset.cache()
        
        # Shuffle
        if shuffle:
            dataset = dataset.shuffle(buffer_size=min(len(file_paths), 10000))
        
        # Batch and prefetch
        dataset = dataset.batch(batch_size)
        dataset = dataset.prefetch(AUTOTUNE)
        
        return dataset
    
    def get_train_dataset(
        self,
        batch_size: int = DEFAULT_BATCH_SIZE,
        shuffle: bool = True,
        cache: bool = True
    ) -> tf.data.Dataset:
        """Get training dataset."""
        paths, labels = self._get_file_paths_and_labels('train')
        return self._create_tf_dataset(
            paths, labels, batch_size, shuffle=shuffle, cache=cache
        )
    
    def get_val_dataset(
        self,
        batch_size: int = DEFAULT_BATCH_SIZE,
        cache: bool = True
    ) -> tf.data.Dataset:
        """Get validation dataset."""
        paths, labels = self._get_file_paths_and_labels('val')
        return self._create_tf_dataset(
            paths, labels, batch_size, shuffle=False, cache=cache
        )
    
    def get_test_dataset(
        self,
        batch_size: int = DEFAULT_BATCH_SIZE,
        cache: bool = True
    ) -> tf.data.Dataset:
        """Get test dataset."""
        paths, labels = self._get_file_paths_and_labels('test')
        return self._create_tf_dataset(
            paths, labels, batch_size, shuffle=False, cache=cache
        )
    
    def get_class_weights(self, split: str = 'train') -> Dict[int, float]:
        """
        Calculate class weights for imbalanced data.
        
        Args:
            split: Which split to use for calculation
            
        Returns:
            Dictionary mapping class index to weight
        """
        _, labels = self._get_file_paths_and_labels(split)
        
        # Count samples per class
        counts = Counter(labels)
        total = len(labels)
        n_classes = len(counts)
        
        # Calculate weights (inverse frequency)
        weights = {}
        for class_idx, count in counts.items():
            weights[class_idx] = total / (n_classes * count)
        
        return weights
    
    def get_sample_counts(self) -> Dict[str, int]:
        """Get number of samples in each split."""
        counts = {}
        for split in ['train', 'val', 'test']:
            try:
                paths, _ = self._get_file_paths_and_labels(split)
                counts[split] = len(paths)
            except FileNotFoundError:
                counts[split] = 0
        return counts
    
    def get_label_name(self, idx: int) -> str:
        """Get label name from index."""
        return self.idx_to_label.get(idx, f'unknown_{idx}')
    
    def get_label_idx(self, name: str) -> int:
        """Get label index from name."""
        return self.label_to_idx.get(name, -1)


# =============================================================================
# NUMPY ARRAY LOADING (Alternative)
# =============================================================================

def load_dataset_as_arrays(
    dataset_dir: str,
    split: str = 'train',
    image_size: Tuple[int, int] = DEFAULT_IMAGE_SIZE,
    grayscale: bool = True,
    normalize: bool = True
) -> Tuple[np.ndarray, np.ndarray, Dict[str, int]]:
    """
    Load a dataset split as numpy arrays.
    
    Useful for smaller datasets or when TF Dataset API is not needed.
    
    Args:
        dataset_dir: Path to dataset directory
        split: 'train', 'val', or 'test'
        image_size: Target image size
        grayscale: Load as grayscale
        normalize: Normalize to [0, 1]
        
    Returns:
        Tuple of (images, labels, label_to_idx)
    """
    dataset = HandwritingDataset(
        dataset_dir,
        image_size=image_size,
        grayscale=grayscale,
        normalize=normalize
    )
    
    paths, labels = dataset._get_file_paths_and_labels(split)
    
    # Load all images
    images = []
    for path in paths:
        image = dataset._load_and_preprocess_image(path)
        images.append(image)
    
    images = np.array(images)
    labels = np.array(labels)
    
    return images, labels, dataset.label_to_idx


# =============================================================================
# DATA VERIFICATION
# =============================================================================

def verify_dataset(dataset_dir: str) -> Dict[str, Any]:
    """
    Verify dataset integrity and get statistics.
    
    Args:
        dataset_dir: Path to dataset directory
        
    Returns:
        Dictionary with verification results
    """
    dataset_path = Path(dataset_dir)
    
    results = {
        'valid': True,
        'errors': [],
        'warnings': [],
        'splits': {},
        'total_samples': 0,
        'num_classes': 0,
    }
    
    # Check metadata
    metadata_path = dataset_path / 'metadata.json'
    if not metadata_path.exists():
        results['warnings'].append("Missing metadata.json")
    
    # Check splits
    for split in ['train', 'val', 'test']:
        split_dir = dataset_path / split
        
        if not split_dir.exists():
            results['errors'].append(f"Missing {split} directory")
            results['valid'] = False
            continue
        
        # Count samples per class
        class_counts = {}
        for class_dir in split_dir.iterdir():
            if class_dir.is_dir():
                count = len(list(class_dir.glob('*.png')))
                class_counts[class_dir.name] = count
                results['total_samples'] += count
        
        results['splits'][split] = {
            'num_classes': len(class_counts),
            'total_samples': sum(class_counts.values()),
            'class_counts': class_counts,
        }
    
    # Get overall class count
    if results['splits']:
        results['num_classes'] = max(
            s['num_classes'] for s in results['splits'].values()
        )
    
    return results


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Data loading utilities')
    parser.add_argument(
        '--dataset', '-d',
        type=str,
        required=True,
        help='Path to dataset directory'
    )
    parser.add_argument(
        '--verify',
        action='store_true',
        help='Verify dataset integrity'
    )
    
    args = parser.parse_args()
    
    if args.verify:
        print("Verifying dataset...")
        results = verify_dataset(args.dataset)
        
        print(f"\nValid: {results['valid']}")
        print(f"Classes: {results['num_classes']}")
        print(f"Total samples: {results['total_samples']}")
        
        for split, info in results['splits'].items():
            print(f"\n{split.upper()}:")
            print(f"  Samples: {info['total_samples']}")
            print(f"  Classes: {info['num_classes']}")
        
        if results['errors']:
            print("\nErrors:")
            for e in results['errors']:
                print(f"  - {e}")
        
        if results['warnings']:
            print("\nWarnings:")
            for w in results['warnings']:
                print(f"  - {w}")
    else:
        # Load and print info
        dataset = HandwritingDataset(args.dataset)
        counts = dataset.get_sample_counts()
        
        print(f"Dataset: {args.dataset}")
        print(f"Classes: {dataset.num_classes}")
        print(f"Input shape: {dataset.input_shape}")
        print(f"\nSamples:")
        for split, count in counts.items():
            print(f"  {split}: {count}")
