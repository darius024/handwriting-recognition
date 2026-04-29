"""
Training Script for Handwriting Recognition Model

Complete training pipeline with:
- Dataset loading from generated data
- Model creation and compilation
- Training with callbacks (early stopping, LR reduction, checkpoints)
- Evaluation and metrics
- Model export

Usage:
    python train.py --dataset data/processed/my_dataset --epochs 50

Author: HandwritingML Contributors
"""

import os
import sys
import json
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

import numpy as np
import tensorflow as tf
from tensorflow.keras.callbacks import (
    ModelCheckpoint,
    EarlyStopping,
    ReduceLROnPlateau,
    TensorBoard,
    CSVLogger
)

from .model import create_model, compile_model, AVAILABLE_MODELS
from .data_loader import HandwritingDataset, verify_dataset


# =============================================================================
# GPU CONFIGURATION
# =============================================================================

def configure_gpu():
    """Configure GPU for training (avoid OOM errors)."""
    gpus = tf.config.experimental.list_physical_devices('GPU')
    
    if gpus:
        try:
            for gpu in gpus:
                tf.config.experimental.set_memory_growth(gpu, True)
            print(f"[INFO] Found {len(gpus)} GPU(s)")
        except RuntimeError as e:
            print(f"[WARNING] GPU configuration error: {e}")
    else:
        print("[INFO] No GPU found, using CPU")


# =============================================================================
# CALLBACKS
# =============================================================================

def create_callbacks(
    output_dir: str,
    patience_early_stop: int = 15,
    patience_reduce_lr: int = 5,
    min_lr: float = 1e-6
) -> list:
    """
    Create training callbacks.
    
    Args:
        output_dir: Directory for saving checkpoints and logs
        patience_early_stop: Epochs without improvement before stopping
        patience_reduce_lr: Epochs without improvement before reducing LR
        min_lr: Minimum learning rate
        
    Returns:
        List of Keras callbacks
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    callbacks = [
        # Save best model based on validation accuracy
        ModelCheckpoint(
            filepath=str(output_path / 'best_model.keras'),
            monitor='val_accuracy',
            mode='max',
            save_best_only=True,
            verbose=1
        ),

        # Early stopping
        EarlyStopping(
            monitor='val_loss',
            patience=patience_early_stop,
            restore_best_weights=True,
            verbose=1
        ),
        
        # Reduce learning rate on plateau
        ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=patience_reduce_lr,
            min_lr=min_lr,
            verbose=1
        ),
        
        # TensorBoard logging
        TensorBoard(
            log_dir=str(output_path / 'tensorboard'),
            histogram_freq=1,
            write_graph=True,
            update_freq='epoch'
        ),
        
        # CSV logging
        CSVLogger(
            str(output_path / 'training_log.csv'),
            separator=',',
            append=False
        )
    ]
    
    return callbacks


# =============================================================================
# TRAINING
# =============================================================================

def train(
    dataset_dir: str,
    output_dir: str,
    model_name: str = 'handwriting',
    epochs: int = 50,
    batch_size: int = 32,
    learning_rate: float = 1e-3,
    optimizer: str = 'adam',
    dropout_rate: float = 0.4,
    use_class_weights: bool = True,
    patience_early_stop: int = 15,
    patience_reduce_lr: int = 5,
    grayscale: bool = True,
    seed: int = 42,
    extra_callbacks: Optional[List[tf.keras.callbacks.Callback]] = None,
) -> Dict[str, Any]:
    """
    Train the handwriting recognition model.
    
    Args:
        dataset_dir: Path to generated dataset
        output_dir: Path for saving model and logs
        model_name: Model architecture ('simple', 'handwriting', 'residual')
        epochs: Maximum training epochs
        batch_size: Training batch size
        learning_rate: Initial learning rate
        optimizer: Optimizer ('adam', 'sgd', 'rmsprop')
        dropout_rate: Dropout rate
        use_class_weights: Balance classes with weights
        patience_early_stop: Early stopping patience
        patience_reduce_lr: LR reduction patience
        grayscale: Use grayscale images
        seed: Random seed
        
    Returns:
        Training results dictionary
    """
    # Set seeds for reproducibility
    np.random.seed(seed)
    tf.random.set_seed(seed)
    
    # Configure GPU
    configure_gpu()
    
    print("=" * 70)
    print("HANDWRITING RECOGNITION - MODEL TRAINING")
    print("=" * 70)
    print()
    
    # Create output directory
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # ==========================================================================
    # STEP 1: Load Dataset
    # ==========================================================================
    print("[1/5] Loading dataset...")
    print(f"      Dataset: {dataset_dir}")
    
    # Verify dataset
    verification = verify_dataset(dataset_dir)
    if not verification['valid']:
        print("\n[ERROR] Dataset verification failed:")
        for error in verification['errors']:
            print(f"  - {error}")
        sys.exit(1)
    
    # Load dataset
    dataset = HandwritingDataset(
        dataset_dir,
        grayscale=grayscale,
        normalize=True
    )
    
    sample_counts = dataset.get_sample_counts()
    print(f"      Classes: {dataset.num_classes}")
    print(f"      Train samples: {sample_counts['train']:,}")
    print(f"      Val samples: {sample_counts['val']:,}")
    print(f"      Test samples: {sample_counts['test']:,}")
    print(f"      Input shape: {dataset.input_shape}")
    
    # Create TF datasets
    train_ds = dataset.get_train_dataset(batch_size=batch_size)
    val_ds = dataset.get_val_dataset(batch_size=batch_size)
    test_ds = dataset.get_test_dataset(batch_size=batch_size)
    
    # Calculate class weights if needed
    class_weights = None
    if use_class_weights:
        class_weights = dataset.get_class_weights()
        print(f"      Using class weights: {len(class_weights)} classes balanced")
    
    # ==========================================================================
    # STEP 2: Create Model
    # ==========================================================================
    print()
    print(f"[2/5] Creating model ({model_name})...")
    
    model = create_model(
        model_name=model_name,
        input_shape=dataset.input_shape,
        num_classes=dataset.num_classes,
        dropout_rate=dropout_rate
    )
    
    model = compile_model(
        model,
        learning_rate=learning_rate,
        optimizer=optimizer
    )
    
    total_params = model.count_params()
    print(f"      Architecture: {model.name}")
    print(f"      Parameters: {total_params:,}")
    
    # ==========================================================================
    # STEP 3: Setup Training
    # ==========================================================================
    print()
    print("[3/5] Setting up training...")
    
    callbacks = create_callbacks(
        output_dir=output_dir,
        patience_early_stop=patience_early_stop,
        patience_reduce_lr=patience_reduce_lr
    )
    if extra_callbacks:
        callbacks = list(callbacks) + list(extra_callbacks)
    
    print(f"      Optimizer: {optimizer}")
    print(f"      Learning rate: {learning_rate}")
    print(f"      Batch size: {batch_size}")
    print(f"      Max epochs: {epochs}")
    print(f"      Early stopping patience: {patience_early_stop}")
    print(f"      Output: {output_dir}")
    
    # ==========================================================================
    # STEP 4: Train
    # ==========================================================================
    print()
    print("[4/5] Training model...")
    print("-" * 70)
    
    start_time = datetime.now()
    
    history = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=epochs,
        callbacks=callbacks,
        class_weight=class_weights,
        verbose=1
    )
    
    training_time = datetime.now() - start_time
    
    print("-" * 70)
    print(f"      Training completed in {training_time}")
    print(f"      Best val_accuracy: {max(history.history['val_accuracy']):.4f}")
    
    # ==========================================================================
    # STEP 5: Evaluate
    # ==========================================================================
    print()
    print("[5/5] Evaluating on test set...")
    
    test_results = model.evaluate(test_ds, verbose=0)
    test_metrics = dict(zip(model.metrics_names, test_results))
    
    print(f"      Test Loss: {test_metrics['loss']:.4f}")
    print(f"      Test Accuracy: {test_metrics['accuracy']:.4f}")
    print(f"      Test Top-3 Accuracy: {test_metrics['top3_accuracy']:.4f}")
    print(f"      Test Top-5 Accuracy: {test_metrics['top5_accuracy']:.4f}")
    
    # The best checkpoint (saved by ModelCheckpoint above) is the artifact
    # consumed at inference time. ``EarlyStopping(restore_best_weights=True)``
    # already rewinds the in-memory weights to that state, so a separate
    # "final" snapshot would just duplicate the best checkpoint.
    final_model_path = output_path / 'best_model.keras'
    
    # Save label mapping
    labels_path = output_path / 'labels.json'
    with open(labels_path, 'w') as f:
        json.dump({
            'label_to_idx': dataset.label_to_idx,
            'idx_to_label': dataset.idx_to_label
        }, f, indent=2)
    
    # Save training config
    config = {
        'dataset_dir': dataset_dir,
        'model_name': model_name,
        'epochs_trained': len(history.history['loss']),
        'epochs_max': epochs,
        'batch_size': batch_size,
        'learning_rate': learning_rate,
        'optimizer': optimizer,
        'dropout_rate': dropout_rate,
        'use_class_weights': use_class_weights,
        'num_classes': dataset.num_classes,
        'input_shape': dataset.input_shape,
        'total_params': total_params,
        'training_time_seconds': training_time.total_seconds(),
        'test_metrics': test_metrics,
        'best_val_accuracy': float(max(history.history['val_accuracy'])),
        'final_val_accuracy': float(history.history['val_accuracy'][-1]),
        'trained_at': datetime.now().isoformat(),
    }
    
    config_path = output_path / 'training_config.json'
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    # ==========================================================================
    # Summary
    # ==========================================================================
    print()
    print("=" * 70)
    print("TRAINING COMPLETE")
    print("=" * 70)
    print(f"\nResults:")
    print(f"  Test Accuracy:     {test_metrics['accuracy']*100:.2f}%")
    print(f"  Top-3 Accuracy:    {test_metrics['top3_accuracy']*100:.2f}%")
    print(f"  Top-5 Accuracy:    {test_metrics['top5_accuracy']*100:.2f}%")
    print(f"\nOutput files:")
    print(f"  Best checkpoint:   {final_model_path}")
    print(f"  Labels:            {labels_path}")
    print(f"  Config:            {config_path}")
    print(f"  Training log:      {output_path / 'training_log.csv'}")
    print(f"  TensorBoard:       {output_path / 'tensorboard'}")
    print()
    
    return {
        'history': history.history,
        'test_metrics': test_metrics,
        'config': config,
        'model_path': str(final_model_path)
    }


# =============================================================================
# MAIN
# =============================================================================

def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Train handwriting recognition model',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    
    # Required arguments
    parser.add_argument(
        '--dataset', '-d',
        type=str,
        required=True,
        help='Path to generated dataset directory'
    )
    
    # Output
    parser.add_argument(
        '--output', '-o',
        type=str,
        default='models/training_output',
        help='Output directory for model and logs'
    )
    
    # Model
    parser.add_argument(
        '--model', '-m',
        type=str,
        default='handwriting',
        choices=list(AVAILABLE_MODELS.keys()),
        help='Model architecture'
    )
    
    # Training parameters
    parser.add_argument(
        '--epochs', '-e',
        type=int,
        default=50,
        help='Maximum training epochs'
    )
    parser.add_argument(
        '--batch-size', '-b',
        type=int,
        default=32,
        help='Training batch size'
    )
    parser.add_argument(
        '--learning-rate', '-lr',
        type=float,
        default=1e-3,
        help='Initial learning rate'
    )
    parser.add_argument(
        '--optimizer',
        type=str,
        default='adam',
        choices=['adam', 'sgd', 'rmsprop'],
        help='Optimizer'
    )
    parser.add_argument(
        '--dropout',
        type=float,
        default=0.4,
        help='Dropout rate'
    )
    
    # Early stopping
    parser.add_argument(
        '--patience',
        type=int,
        default=15,
        help='Early stopping patience'
    )
    
    # Other
    parser.add_argument(
        '--no-class-weights',
        action='store_true',
        help='Disable class weights'
    )
    parser.add_argument(
        '--rgb',
        action='store_true',
        help='Use RGB images instead of grayscale'
    )
    parser.add_argument(
        '--seed',
        type=int,
        default=42,
        help='Random seed'
    )
    parser.add_argument(
        '--config',
        type=str,
        default=None,
        help='Optional YAML configuration file. Values override the argparse '
             'defaults but explicit command-line flags still win.'
    )

    args = parser.parse_args()

    # Layer in YAML config (if provided) before running. Explicit CLI flags
    # have already been applied to ``args`` so we only overwrite values that
    # are still at their argparse default.
    if args.config:
        from .config import load_config

        loaded = load_config(args.config)
        cli_defaults = {
            action.dest: action.default
            for action in parser._actions
        }

        def apply(name: str, value) -> None:
            if getattr(args, name) == cli_defaults.get(name):
                setattr(args, name, value)

        apply('epochs', loaded.training.epochs)
        apply('batch_size', loaded.training.batch_size)
        apply('learning_rate', loaded.training.learning_rate)
        apply('optimizer', loaded.training.optimizer)
        apply('dropout', loaded.training.model.dropout_rate)
        apply('patience', loaded.training.patience_early_stop)
        apply('seed', loaded.training.random_seed)
        apply('model', loaded.training.model.architecture)
    
    # Run training
    train(
        dataset_dir=args.dataset,
        output_dir=args.output,
        model_name=args.model,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.learning_rate,
        optimizer=args.optimizer,
        dropout_rate=args.dropout,
        use_class_weights=not args.no_class_weights,
        patience_early_stop=args.patience,
        grayscale=not args.rgb,
        seed=args.seed
    )


if __name__ == "__main__":
    main()
