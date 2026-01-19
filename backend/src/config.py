"""
Configuration Management for Handwriting Recognition

Centralized configuration for dataset generation, training, and inference.
All parameters can be customized via YAML files or programmatically.

Author: HandwritingML Contributors
"""

import os
import yaml
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Tuple, Dict, Any, Optional


# =============================================================================
# DEFAULT PATHS
# =============================================================================

# Get the backend root directory
BACKEND_ROOT = Path(__file__).parent.parent

# Default directories
DATA_DIR = BACKEND_ROOT / 'data'
RAW_DATA_DIR = DATA_DIR / 'raw'
PROCESSED_DATA_DIR = DATA_DIR / 'processed'
MODELS_DIR = BACKEND_ROOT / 'models'
CHECKPOINTS_DIR = MODELS_DIR / 'checkpoints'
LOGS_DIR = BACKEND_ROOT / 'logs'
CONFIGS_DIR = BACKEND_ROOT / 'configs'


# =============================================================================
# CONFIGURATION DATACLASSES
# =============================================================================

@dataclass
class ImageConfig:
    """Image processing configuration."""
    target_size: Tuple[int, int] = (64, 64)
    grayscale: bool = True
    normalize: bool = True
    
    @property
    def channels(self) -> int:
        return 1 if self.grayscale else 3
    
    @property
    def input_shape(self) -> Tuple[int, int, int]:
        return (*self.target_size, self.channels)


@dataclass
class AugmentationConfig:
    """Data augmentation configuration."""
    # Geometric transformations
    rotation_range: Tuple[float, float] = (-15, 15)
    shear_range: Tuple[float, float] = (-0.2, 0.2)
    scale_range: Tuple[float, float] = (0.85, 1.15)
    translate_range: Tuple[float, float] = (-0.1, 0.1)
    
    # Elastic deformation
    elastic_alpha: float = 25
    elastic_sigma: float = 4
    
    # Augmentation probabilities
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


@dataclass
class DatasetConfig:
    """Dataset generation configuration."""
    samples_per_char: int = 200
    train_split: float = 0.7
    val_split: float = 0.15
    test_split: float = 0.15
    random_seed: int = 42
    
    image: ImageConfig = field(default_factory=ImageConfig)
    augmentation: AugmentationConfig = field(default_factory=AugmentationConfig)


@dataclass
class ModelConfig:
    """Model architecture configuration."""
    architecture: str = 'handwriting'  # 'simple', 'handwriting', 'residual'
    dropout_rate: float = 0.4
    use_batch_norm: bool = True
    l2_regularization: float = 1e-4


@dataclass 
class TrainingConfig:
    """Training configuration."""
    epochs: int = 50
    batch_size: int = 32
    learning_rate: float = 1e-3
    optimizer: str = 'adam'  # 'adam', 'sgd', 'rmsprop'
    label_smoothing: float = 0.1
    
    # Callbacks
    patience_early_stop: int = 15
    patience_reduce_lr: int = 5
    min_lr: float = 1e-6
    
    # Regularization
    use_class_weights: bool = True
    
    # Reproducibility
    random_seed: int = 42
    
    model: ModelConfig = field(default_factory=ModelConfig)


@dataclass
class Config:
    """Main configuration container."""
    dataset: DatasetConfig = field(default_factory=DatasetConfig)
    training: TrainingConfig = field(default_factory=TrainingConfig)
    
    # Paths (can be overridden)
    data_dir: str = str(DATA_DIR)
    raw_data_dir: str = str(RAW_DATA_DIR)
    processed_data_dir: str = str(PROCESSED_DATA_DIR)
    models_dir: str = str(MODELS_DIR)
    checkpoints_dir: str = str(CHECKPOINTS_DIR)
    logs_dir: str = str(LOGS_DIR)


# =============================================================================
# CONFIGURATION LOADING/SAVING
# =============================================================================

def load_config(config_path: str) -> Config:
    """
    Load configuration from YAML file.
    
    Args:
        config_path: Path to YAML config file
        
    Returns:
        Config object
    """
    with open(config_path, 'r') as f:
        config_dict = yaml.safe_load(f)
    
    return dict_to_config(config_dict)


def save_config(config: Config, config_path: str):
    """
    Save configuration to YAML file.
    
    Args:
        config: Config object
        config_path: Path to save YAML file
    """
    config_dict = config_to_dict(config)
    
    with open(config_path, 'w') as f:
        yaml.dump(config_dict, f, default_flow_style=False, sort_keys=False)


def config_to_dict(config: Config) -> Dict[str, Any]:
    """Convert Config object to dictionary."""
    return asdict(config)


def dict_to_config(config_dict: Dict[str, Any]) -> Config:
    """Convert dictionary to Config object."""
    # Handle nested dataclasses
    if 'dataset' in config_dict:
        dataset_dict = config_dict['dataset']
        if 'image' in dataset_dict:
            dataset_dict['image'] = ImageConfig(**dataset_dict['image'])
        if 'augmentation' in dataset_dict:
            dataset_dict['augmentation'] = AugmentationConfig(**dataset_dict['augmentation'])
        config_dict['dataset'] = DatasetConfig(**dataset_dict)
    
    if 'training' in config_dict:
        training_dict = config_dict['training']
        if 'model' in training_dict:
            training_dict['model'] = ModelConfig(**training_dict['model'])
        config_dict['training'] = TrainingConfig(**training_dict)
    
    return Config(**config_dict)


def get_default_config() -> Config:
    """Get default configuration."""
    return Config()


# =============================================================================
# QUICK PRESET CONFIGURATIONS
# =============================================================================

def get_quick_training_config() -> Config:
    """Configuration for quick training (fewer samples, epochs)."""
    config = Config()
    config.dataset.samples_per_char = 50
    config.training.epochs = 20
    config.training.batch_size = 64
    config.training.patience_early_stop = 5
    config.training.model.architecture = 'simple'
    return config


def get_full_training_config() -> Config:
    """Configuration for full production training."""
    config = Config()
    config.dataset.samples_per_char = 500
    config.training.epochs = 100
    config.training.batch_size = 32
    config.training.patience_early_stop = 20
    config.training.model.architecture = 'residual'
    config.training.model.dropout_rate = 0.5
    return config


def get_testing_config() -> Config:
    """Configuration for testing (minimal samples)."""
    config = Config()
    config.dataset.samples_per_char = 10
    config.training.epochs = 2
    config.training.batch_size = 16
    config.training.model.architecture = 'simple'
    return config


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    # Print default configuration
    config = get_default_config()
    
    print("=" * 60)
    print("DEFAULT CONFIGURATION")
    print("=" * 60)
    
    config_dict = config_to_dict(config)
    print(yaml.dump(config_dict, default_flow_style=False, sort_keys=False))
    
    # Save default config
    default_config_path = CONFIGS_DIR / 'default_config.yaml'
    CONFIGS_DIR.mkdir(parents=True, exist_ok=True)
    save_config(config, default_config_path)
    print(f"\nDefault config saved to: {default_config_path}")
