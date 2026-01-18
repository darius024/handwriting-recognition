"""
CNN Model Definition for Handwriting Recognition

This module defines the Convolutional Neural Network architecture
for classifying handwritten characters into 76 classes.
"""

import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Dense, Flatten, Dropout


# Character class mapping
CHARACTER_CLASSES = (
    list("abcdefghijklmnopqrstuvwxyz") +  # lowercase a-z (26)
    list("ABCDEFGHIJKLMNOPQRSTUVWXYZ") +  # uppercase A-Z (26)
    list("0123456789") +                   # digits 0-9 (10)
    list("!\"#$@%*/+-.:;?<>=^()[]{}\\")    # special characters (14)
)

NUM_CLASSES = len(CHARACTER_CLASSES)  # 76
INPUT_SHAPE = (64, 64, 3)


def create_model(input_shape: tuple = INPUT_SHAPE, num_classes: int = NUM_CLASSES) -> Sequential:
    """
    Create the CNN model for handwriting recognition.
    
    Architecture:
        Input (64×64×3) → Conv2D(32) → MaxPool → Conv2D(64) → MaxPool →
        Conv2D(64) → MaxPool → Flatten → Dense(64) → Dense(76) → Softmax
    
    Args:
        input_shape: Shape of input images (height, width, channels)
        num_classes: Number of output classes
        
    Returns:
        Compiled Keras Sequential model
    """
    model = Sequential([
        # First convolutional block
        Conv2D(32, (3, 3), activation='relu', input_shape=input_shape),
        MaxPooling2D(pool_size=(2, 2)),
        
        # Second convolutional block
        Conv2D(64, (3, 3), activation='relu'),
        MaxPooling2D(pool_size=(2, 2)),
        
        # Third convolutional block
        Conv2D(64, (3, 3), activation='relu'),
        MaxPooling2D(pool_size=(2, 2)),
        
        # Fully connected layers
        Flatten(),
        Dense(64, activation='relu'),
        Dense(num_classes, activation='softmax')
    ])
    
    return model


def compile_model(model: Sequential, learning_rate: float = 0.001) -> Sequential:
    """
    Compile the model with optimizer, loss, and metrics.
    
    Args:
        model: Keras model to compile
        learning_rate: Learning rate for Adam optimizer
        
    Returns:
        Compiled model
    """
    optimizer = tf.keras.optimizers.Adam(learning_rate=learning_rate)
    
    model.compile(
        optimizer=optimizer,
        loss=tf.keras.losses.SparseCategoricalCrossentropy(from_logits=False),
        metrics=['accuracy']
    )
    
    return model


def get_model_summary(model: Sequential) -> str:
    """Get a string representation of the model summary."""
    string_list = []
    model.summary(print_fn=lambda x: string_list.append(x))
    return "\n".join(string_list)


if __name__ == "__main__":
    # Test model creation
    model = create_model()
    model = compile_model(model)
    print(get_model_summary(model))
    print(f"\nTotal classes: {NUM_CLASSES}")
    print(f"Total parameters: {model.count_params():,}")
