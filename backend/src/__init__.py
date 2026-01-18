"""
Handwriting Recognition ML Backend

A complete machine learning pipeline for handwriting character recognition.

Modules:
    - augmentation: Handwriting-specific data augmentation
    - dataset_generator: Generate augmented datasets from samples  
    - data_loader: Efficient data loading for training
    - model: CNN architectures (SimpleNet, HandwritingNet, ResidualNet)
    - train: Complete training pipeline
    - inference: Make predictions with trained models
    - config: Centralized configuration management

Quick Start:
    1. Generate dataset:
        python -m src.dataset_generator -s data/raw/UserName -o data/processed/dataset -n 200
    
    2. Train model:
        python -m src.train -d data/processed/dataset -o models/my_model -e 50
    
    3. Run inference:
        python -m src.inference -m models/my_model/best_model.keras -i image.png

Author: Aron Darius-Ioan
"""

__version__ = "2.0.0"
__author__ = "Aron Darius-Ioan"

# Core exports
from .augmentation import (
    HandwritingAugmenter,
    augment_image,
    generate_augmented_samples,
    elastic_transform,
    random_rotation,
    random_shear,
)

from .dataset_generator import (
    DatasetGenerator,
    generate_dataset,
    list_available_profiles,
)

from .data_loader import (
    HandwritingDataset,
    load_dataset_as_arrays,
    verify_dataset,
)

from .model import (
    create_model,
    compile_model,
    create_simple_net,
    create_handwriting_net,
    create_residual_net,
    AVAILABLE_MODELS,
)

from .inference import (
    HandwritingRecognizer,
    load_recognizer,
    predict_single,
    recognize_text_line,
)

from .config import (
    Config,
    get_default_config,
    load_config,
    save_config,
)
