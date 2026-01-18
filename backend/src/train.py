"""
Training Script for Handwriting Recognition Model

This module provides functions for training the CNN model
on handwriting samples.
"""

import os
import argparse
from datetime import datetime
from typing import Optional, Tuple

import numpy as np
import tensorflow as tf
from tensorflow.keras.callbacks import (
    ModelCheckpoint,
    EarlyStopping,
    TensorBoard,
    ReduceLROnPlateau
)

from model import create_model, compile_model
from data_loader import (
    load_dataset_from_directory,
    create_train_val_test_split,
    create_tf_dataset
)


def get_callbacks(
    checkpoint_dir: str,
    log_dir: Optional[str] = None,
    patience: int = 10
) -> list:
    """
    Create training callbacks.
    
    Args:
        checkpoint_dir: Directory to save model checkpoints
        log_dir: Directory for TensorBoard logs
        patience: Patience for early stopping
        
    Returns:
        List of Keras callbacks
    """
    os.makedirs(checkpoint_dir, exist_ok=True)
    
    callbacks = [
        # Save best model
        ModelCheckpoint(
            filepath=os.path.join(checkpoint_dir, 'best_model.keras'),
            monitor='val_accuracy',
            save_best_only=True,
            mode='max',
            verbose=1
        ),
        
        # Save periodic checkpoints
        ModelCheckpoint(
            filepath=os.path.join(checkpoint_dir, 'checkpoint_epoch_{epoch:02d}.keras'),
            save_freq='epoch',
            verbose=0
        ),
        
        # Early stopping
        EarlyStopping(
            monitor='val_loss',
            patience=patience,
            restore_best_weights=True,
            verbose=1
        ),
        
        # Learning rate reduction
        ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=5,
            min_lr=1e-6,
            verbose=1
        )
    ]
    
    # TensorBoard logging
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)
        callbacks.append(
            TensorBoard(
                log_dir=log_dir,
                histogram_freq=1,
                write_graph=True
            )
        )
    
    return callbacks


def train_model(
    data_path: str,
    checkpoint_dir: str = 'models/checkpoints',
    epochs: int = 50,
    batch_size: int = 32,
    learning_rate: float = 0.001,
    validation_split: float = 0.15,
    test_split: float = 0.15
) -> Tuple[tf.keras.Model, dict]:
    """
    Train the handwriting recognition model.
    
    Args:
        data_path: Path to training data directory
        checkpoint_dir: Directory for saving checkpoints
        epochs: Number of training epochs
        batch_size: Training batch size
        learning_rate: Initial learning rate
        validation_split: Fraction of data for validation
        test_split: Fraction of data for testing
        
    Returns:
        Tuple of (trained model, training history)
    """
    print("=" * 60)
    print("HANDWRITING RECOGNITION MODEL TRAINING")
    print("=" * 60)
    
    # Load dataset
    print("\n[1/4] Loading dataset...")
    images, labels, class_names = load_dataset_from_directory(data_path)
    print(f"  Loaded {len(images)} images across {len(class_names)} classes")
    
    # Split dataset
    print("\n[2/4] Splitting dataset...")
    x_train, x_val, x_test, y_train, y_val, y_test = create_train_val_test_split(
        images, labels,
        val_split=validation_split,
        test_split=test_split
    )
    print(f"  Training:   {len(x_train)} samples")
    print(f"  Validation: {len(x_val)} samples")
    print(f"  Test:       {len(x_test)} samples")
    
    # Create model
    print("\n[3/4] Creating model...")
    model = create_model(
        input_shape=x_train[0].shape,
        num_classes=len(class_names)
    )
    model = compile_model(model, learning_rate=learning_rate)
    print(f"  Total parameters: {model.count_params():,}")
    
    # Setup callbacks
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_dir = os.path.join('logs', timestamp)
    callbacks = get_callbacks(checkpoint_dir, log_dir)
    
    # Train model
    print("\n[4/4] Training model...")
    print("-" * 60)
    
    history = model.fit(
        x_train, y_train,
        validation_data=(x_val, y_val),
        epochs=epochs,
        batch_size=batch_size,
        callbacks=callbacks,
        verbose=1
    )
    
    # Evaluate on test set
    print("\n" + "=" * 60)
    print("EVALUATION ON TEST SET")
    print("=" * 60)
    
    test_loss, test_accuracy = model.evaluate(x_test, y_test, verbose=0)
    print(f"  Test Loss:     {test_loss:.4f}")
    print(f"  Test Accuracy: {test_accuracy:.4f} ({test_accuracy * 100:.2f}%)")
    
    # Save final model
    final_model_path = os.path.join(checkpoint_dir, 'final_model.keras')
    model.save(final_model_path)
    print(f"\n  Final model saved to: {final_model_path}")
    
    # Save class names mapping
    class_map_path = os.path.join(checkpoint_dir, 'class_names.txt')
    with open(class_map_path, 'w') as f:
        for idx, name in enumerate(class_names):
            f.write(f"{idx}\t{name}\n")
    print(f"  Class mapping saved to: {class_map_path}")
    
    return model, history.history


def main():
    """Main entry point for training script."""
    parser = argparse.ArgumentParser(description='Train Handwriting Recognition Model')
    
    parser.add_argument(
        '--data-path', '-d',
        type=str,
        required=True,
        help='Path to training data directory'
    )
    parser.add_argument(
        '--checkpoint-dir', '-c',
        type=str,
        default='models/checkpoints',
        help='Directory for model checkpoints'
    )
    parser.add_argument(
        '--epochs', '-e',
        type=int,
        default=50,
        help='Number of training epochs'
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
        default=0.001,
        help='Initial learning rate'
    )
    
    args = parser.parse_args()
    
    train_model(
        data_path=args.data_path,
        checkpoint_dir=args.checkpoint_dir,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.learning_rate
    )


if __name__ == "__main__":
    main()
