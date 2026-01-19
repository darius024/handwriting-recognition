"""
Handwriting Recognition ML Backend

A complete machine learning pipeline for handwriting character recognition
and handwriting generation from text.

Modules:
    - augmentation: Handwriting-specific data augmentation
    - dataset_generator: Generate augmented datasets from samples  
    - data_loader: Efficient data loading for training
    - model: CNN architectures (SimpleNet, HandwritingNet, ResidualNet)
    - train: Complete training pipeline
    - inference: Make predictions with trained models
    - text_to_handwriting: Generate handwriting from text
    - config: Centralized configuration management
    - utils: Utility functions
    - api: REST API server

Quick Start:
    1. Generate dataset:
        python -m src.dataset_generator -s data/raw/UserName -o data/processed/dataset -n 200
    
    2. Train model:
        python -m src.train -d data/processed/dataset -o models/my_model -e 50
    
    3. Run inference:
        python -m src.inference -m models/my_model/best_model.keras -i image.png

    4. Generate handwriting:
        python -m src.text_to_handwriting "Hello World" -u UserName -o output.png

    5. Start API server:
        python run_server.py

Author: HandwritingML Contributors
"""

__version__ = "2.1.0"
__author__ = "HandwritingML Contributors"

# Note: Lazy imports to avoid loading TensorFlow when not needed
# Direct imports available in individual modules
