"""
Dataset Generator for Handwriting Recognition

This module generates a complete training dataset from a single user's
handwriting samples by applying extensive augmentation to each character.

The goal is to take ONE image per character and generate hundreds of 
variations to train a robust model that generalizes well.

Workflow:
    1. Load original character images from user profile
    2. Apply augmentation to generate many samples per character
    3. Save augmented dataset in organized structure
    4. Create train/validation/test splits
    5. Generate metadata and statistics

Author: HandwritingML Contributors
"""

import os
import cv2
import json
import numpy as np
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any
from collections import defaultdict
import shutil
from tqdm import tqdm

from .augmentation import HandwritingAugmenter, center_and_pad, ensure_grayscale


# =============================================================================
# CHARACTER LABEL MAPPING
# =============================================================================

# Standard character classes for handwriting recognition
# Maps folder names to standardized labels
# Folder names use readable format from CharacterInput.cs

FOLDER_TO_LABEL = {
    # Lowercase letters - direct mapping
    'a': 'a', 'b': 'b', 'c': 'c', 'd': 'd', 'e': 'e', 'f': 'f', 'g': 'g',
    'h': 'h', 'i': 'i', 'j': 'j', 'k': 'k', 'l': 'l', 'm': 'm', 'n': 'n',
    'o': 'o', 'p': 'p', 'q': 'q', 'r': 'r', 's': 's', 't': 't', 'u': 'u',
    'v': 'v', 'w': 'w', 'x': 'x', 'y': 'y', 'z': 'z',
    
    # Digits - direct mapping
    '0': '0', '1': '1', '2': '2', '3': '3', '4': '4',
    '5': '5', '6': '6', '7': '7', '8': '8', '9': '9',
    
    # Special characters - readable folder names
    'exclamation': 'exclamation',
    'quote': 'quote',
    'hashtag': 'hashtag',
    'dollar': 'dollar',
    'at': 'at',
    'percent': 'percent',
    'asterisk': 'asterisk',
    'slash': 'slash',
    'plus': 'plus',
    'dash': 'dash',
    'period': 'period',
    'colon': 'colon',
    'semicolon': 'semicolon',
    'question': 'question',
    'less': 'less',
    'greater': 'greater',
    'equals': 'equals',
    'caret': 'caret',
    'lparen': 'lparen',
    'rparen': 'rparen',
    'lbracket': 'lbracket',
    'rbracket': 'rbracket',
    'lbrace': 'lbrace',
    'rbrace': 'rbrace',
    'underscore': 'underscore',
    'backslash': 'backslash',
    'ampersand': 'ampersand',
    'comma': 'comma',
    'apostrophe': 'apostrophe',
}

# Reverse mapping: label -> display character
LABEL_TO_CHAR = {
    'exclamation': '!',
    'quote': '"',
    'hashtag': '#',
    'dollar': '$',
    'at': '@',
    'percent': '%',
    'asterisk': '*',
    'slash': '/',
    'plus': '+',
    'dash': '-',
    'period': '.',
    'colon': ':',
    'semicolon': ';',
    'question': '?',
    'less': '<',
    'greater': '>',
    'equals': '=',
    'caret': '^',
    'lparen': '(',
    'rparen': ')',
    'lbracket': '[',
    'rbracket': ']',
    'lbrace': '{',
    'rbrace': '}',
    'underscore': '_',
    'backslash': '\\',
    'ampersand': '&',
    'comma': ',',
    'apostrophe': "'",
}


def normalize_label(folder_name: str) -> str:
    """
    Normalize a folder name to a standard label.
    
    Args:
        folder_name: Original folder name
        
    Returns:
        Standardized label string
    """
    # Check direct mapping
    if folder_name in FOLDER_TO_LABEL:
        return FOLDER_TO_LABEL[folder_name]
    
    # Check lowercase
    lower = folder_name.lower()
    if lower in FOLDER_TO_LABEL:
        return FOLDER_TO_LABEL[lower]
    
    # Return as-is if no mapping found
    return folder_name


def get_display_char(label: str) -> str:
    """Get the display character for a label."""
    if label in LABEL_TO_CHAR:
        return LABEL_TO_CHAR[label]
    return label


# =============================================================================
# DATASET GENERATOR CLASS
# =============================================================================

class DatasetGenerator:
    """
    Generates an augmented dataset from single user handwriting samples.
    
    Takes one image per character and creates hundreds of variations using
    handwriting-specific augmentation techniques.
    
    Example:
        generator = DatasetGenerator(
            source_dir='data/raw/sample_user',
            output_dir='data/processed/sample_dataset',
            samples_per_char=200
        )
        generator.generate()
    """
    
    def __init__(
        self,
        source_dir: str,
        output_dir: str,
        samples_per_char: int = 200,
        target_size: Tuple[int, int] = (64, 64),
        train_split: float = 0.7,
        val_split: float = 0.15,
        test_split: float = 0.15,
        grayscale: bool = True,
        augmenter_config: Optional[Dict] = None,
        random_seed: int = 42
    ):
        """
        Initialize the dataset generator.
        
        Args:
            source_dir: Directory containing original character samples
            output_dir: Directory for the generated dataset
            samples_per_char: Number of augmented samples per character
            target_size: Output image size (width, height)
            train_split: Fraction for training set
            val_split: Fraction for validation set
            test_split: Fraction for test set
            grayscale: Convert images to grayscale
            augmenter_config: Custom config for HandwritingAugmenter
            random_seed: Random seed for reproducibility
        """
        self.source_dir = Path(source_dir)
        self.output_dir = Path(output_dir)
        self.samples_per_char = samples_per_char
        self.target_size = target_size
        self.train_split = train_split
        self.val_split = val_split
        self.test_split = test_split
        self.grayscale = grayscale
        self.random_seed = random_seed
        
        # Validate splits
        assert abs(train_split + val_split + test_split - 1.0) < 0.001, \
            "Splits must sum to 1.0"
        
        # Initialize augmenter
        config = augmenter_config or {}
        config['target_size'] = target_size
        self.augmenter = HandwritingAugmenter(**config)
        
        # Set random seeds
        np.random.seed(random_seed)
        
        # Statistics
        self.stats = {
            'source_dir': str(self.source_dir),
            'output_dir': str(self.output_dir),
            'samples_per_char': samples_per_char,
            'target_size': target_size,
            'grayscale': grayscale,
            'generated_at': None,
            'classes': {},
            'total_samples': 0,
            'train_samples': 0,
            'val_samples': 0,
            'test_samples': 0,
        }
    
    def find_source_images(self) -> Dict[str, List[Path]]:
        """
        Find all source images organized by character class.
        
        Returns:
            Dictionary mapping label to list of image paths
        """
        images_by_class = defaultdict(list)
        valid_extensions = {'.png', '.jpg', '.jpeg', '.bmp', '.tiff'}
        
        if not self.source_dir.exists():
            raise FileNotFoundError(f"Source directory not found: {self.source_dir}")
        
        # Iterate through character folders
        for char_folder in self.source_dir.iterdir():
            if not char_folder.is_dir():
                continue
            
            label = normalize_label(char_folder.name)
            
            # Find all images in the folder
            for img_file in char_folder.iterdir():
                if img_file.suffix.lower() in valid_extensions:
                    images_by_class[label].append(img_file)
        
        return dict(images_by_class)
    
    def load_image(self, image_path: Path) -> np.ndarray:
        """
        Load an image from disk.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Image as numpy array
        """
        image = cv2.imread(str(image_path), cv2.IMREAD_UNCHANGED)
        
        if image is None:
            raise ValueError(f"Could not load image: {image_path}")
        
        # Convert to grayscale if requested
        if self.grayscale and len(image.shape) == 3:
            image = ensure_grayscale(image)
        
        return image
    
    def generate_class_samples(
        self,
        label: str,
        source_images: List[Path]
    ) -> List[np.ndarray]:
        """
        Generate augmented samples for a single character class.
        
        If there are multiple source images, distributes samples among them.
        
        Args:
            label: Character label
            source_images: List of source image paths
            
        Returns:
            List of augmented images
        """
        all_samples = []
        
        # Distribute samples among source images
        samples_per_source = self.samples_per_char // len(source_images)
        remaining = self.samples_per_char % len(source_images)
        
        for idx, img_path in enumerate(source_images):
            # Load source image
            image = self.load_image(img_path)
            
            # Calculate samples for this source
            n_samples = samples_per_source + (1 if idx < remaining else 0)
            
            # Generate augmented samples
            samples = self.augmenter.generate_samples(
                image,
                num_samples=n_samples,
                include_original=(idx == 0)  # Include original from first image
            )
            
            all_samples.extend(samples)
        
        return all_samples
    
    def split_samples(
        self,
        samples: List[np.ndarray]
    ) -> Tuple[List[np.ndarray], List[np.ndarray], List[np.ndarray]]:
        """
        Split samples into train/validation/test sets.
        
        Args:
            samples: List of all samples
            
        Returns:
            Tuple of (train, val, test) sample lists
        """
        # Shuffle samples
        indices = np.random.permutation(len(samples))
        
        n_train = int(len(samples) * self.train_split)
        n_val = int(len(samples) * self.val_split)
        
        train_idx = indices[:n_train]
        val_idx = indices[n_train:n_train + n_val]
        test_idx = indices[n_train + n_val:]
        
        train = [samples[i] for i in train_idx]
        val = [samples[i] for i in val_idx]
        test = [samples[i] for i in test_idx]
        
        return train, val, test
    
    def save_samples(
        self,
        samples: List[np.ndarray],
        label: str,
        split: str,
        start_idx: int = 0
    ) -> int:
        """
        Save samples to disk.
        
        Args:
            samples: List of images
            label: Character label
            split: 'train', 'val', or 'test'
            start_idx: Starting index for filenames
            
        Returns:
            Number of samples saved
        """
        output_path = self.output_dir / split / label
        output_path.mkdir(parents=True, exist_ok=True)
        
        for idx, sample in enumerate(samples):
            filename = f"{label}_{start_idx + idx:05d}.png"
            filepath = output_path / filename
            cv2.imwrite(str(filepath), sample)
        
        return len(samples)
    
    def generate(self, show_progress: bool = True) -> Dict[str, Any]:
        """
        Generate the complete augmented dataset.
        
        Args:
            show_progress: Show progress bar
            
        Returns:
            Statistics dictionary
        """
        print("=" * 60)
        print("DATASET GENERATION")
        print("=" * 60)
        print(f"\nSource: {self.source_dir}")
        print(f"Output: {self.output_dir}")
        print(f"Samples per character: {self.samples_per_char}")
        print(f"Target size: {self.target_size}")
        print(f"Grayscale: {self.grayscale}")
        print()
        
        # Find source images
        print("[1/4] Scanning source images...")
        source_images = self.find_source_images()
        print(f"      Found {len(source_images)} character classes")
        
        # Create output directories
        print("[2/4] Creating output directories...")
        if self.output_dir.exists():
            shutil.rmtree(self.output_dir)
        
        for split in ['train', 'val', 'test']:
            (self.output_dir / split).mkdir(parents=True, exist_ok=True)
        
        # Generate samples for each class
        print("[3/4] Generating augmented samples...")
        
        iterator = source_images.items()
        if show_progress:
            iterator = tqdm(list(iterator), desc="      Processing")
        
        label_to_idx = {}
        total_train = total_val = total_test = 0
        
        for label, paths in iterator:
            # Generate samples
            samples = self.generate_class_samples(label, paths)
            
            # Split into train/val/test
            train, val, test = self.split_samples(samples)
            
            # Save samples
            self.save_samples(train, label, 'train')
            self.save_samples(val, label, 'val')
            self.save_samples(test, label, 'test')
            
            # Update statistics
            label_to_idx[label] = len(label_to_idx)
            self.stats['classes'][label] = {
                'source_images': len(paths),
                'total_samples': len(samples),
                'train': len(train),
                'val': len(val),
                'test': len(test),
                'display_char': get_display_char(label),
            }
            
            total_train += len(train)
            total_val += len(val)
            total_test += len(test)
        
        # Update stats
        self.stats['generated_at'] = datetime.now().isoformat()
        self.stats['num_classes'] = len(source_images)
        self.stats['total_samples'] = total_train + total_val + total_test
        self.stats['train_samples'] = total_train
        self.stats['val_samples'] = total_val
        self.stats['test_samples'] = total_test
        self.stats['label_to_idx'] = label_to_idx
        
        # Save metadata
        print("[4/4] Saving metadata...")
        self._save_metadata()
        
        # Print summary
        print()
        print("=" * 60)
        print("GENERATION COMPLETE")
        print("=" * 60)
        print(f"\nClasses: {self.stats['num_classes']}")
        print(f"Total samples: {self.stats['total_samples']:,}")
        print(f"  - Train: {total_train:,} ({100*self.train_split:.0f}%)")
        print(f"  - Val:   {total_val:,} ({100*self.val_split:.0f}%)")
        print(f"  - Test:  {total_test:,} ({100*self.test_split:.0f}%)")
        print(f"\nOutput: {self.output_dir}")
        print()
        
        return self.stats
    
    def _save_metadata(self):
        """Save dataset metadata to JSON."""
        metadata_path = self.output_dir / 'metadata.json'
        
        with open(metadata_path, 'w') as f:
            json.dump(self.stats, f, indent=2)
        
        # Also save label mapping as simple text file
        labels_path = self.output_dir / 'labels.txt'
        with open(labels_path, 'w') as f:
            for label, idx in sorted(self.stats['label_to_idx'].items(), key=lambda x: x[1]):
                display = get_display_char(label)
                f.write(f"{idx}\t{label}\t{display}\n")
        
        # Save augmenter config
        config_path = self.output_dir / 'augmenter_config.json'
        with open(config_path, 'w') as f:
            json.dump(self.augmenter.get_config(), f, indent=2)


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def generate_dataset(
    source_dir: str,
    output_dir: str,
    samples_per_char: int = 200,
    target_size: Tuple[int, int] = (64, 64),
    **kwargs
) -> Dict[str, Any]:
    """
    Convenience function to generate a dataset.
    
    Args:
        source_dir: Path to source character images
        output_dir: Path for output dataset
        samples_per_char: Samples to generate per character
        target_size: Output image size
        **kwargs: Additional arguments for DatasetGenerator
        
    Returns:
        Dataset statistics
    """
    generator = DatasetGenerator(
        source_dir=source_dir,
        output_dir=output_dir,
        samples_per_char=samples_per_char,
        target_size=target_size,
        **kwargs
    )
    return generator.generate()


def list_available_profiles(data_dir: str = 'data/raw') -> List[str]:
    """
    List available user profiles in the raw data directory.
    
    Args:
        data_dir: Path to raw data directory
        
    Returns:
        List of profile names (directories)
    """
    data_path = Path(data_dir)
    if not data_path.exists():
        return []
    
    profiles = [d.name for d in data_path.iterdir() if d.is_dir()]
    return sorted(profiles)


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Generate augmented handwriting dataset'
    )
    parser.add_argument(
        '--source', '-s',
        type=str,
        required=True,
        help='Source directory with character folders'
    )
    parser.add_argument(
        '--output', '-o',
        type=str,
        required=True,
        help='Output directory for generated dataset'
    )
    parser.add_argument(
        '--samples', '-n',
        type=int,
        default=200,
        help='Number of samples per character (default: 200)'
    )
    parser.add_argument(
        '--size',
        type=int,
        default=64,
        help='Target image size (default: 64)'
    )
    parser.add_argument(
        '--train-split',
        type=float,
        default=0.7,
        help='Training set fraction (default: 0.7)'
    )
    parser.add_argument(
        '--val-split',
        type=float,
        default=0.15,
        help='Validation set fraction (default: 0.15)'
    )
    parser.add_argument(
        '--seed',
        type=int,
        default=42,
        help='Random seed (default: 42)'
    )
    
    args = parser.parse_args()
    
    generate_dataset(
        source_dir=args.source,
        output_dir=args.output,
        samples_per_char=args.samples,
        target_size=(args.size, args.size),
        train_split=args.train_split,
        val_split=args.val_split,
        test_split=1.0 - args.train_split - args.val_split,
        random_seed=args.seed
    )
