"""
CNN Model Architectures for Handwriting Recognition

This module provides CNN architectures optimized for handwriting character
recognition. Multiple architectures are available from simple to complex.

Models:
    - SimpleNet: Basic CNN for quick training (~50K parameters)
    - HandwritingNet: Main architecture (~200K parameters)
    - ResidualNet: Deeper architecture with residual connections (~500K parameters)

All models accept grayscale (1 channel) or RGB (3 channel) input.

Author: HandwritingML Contributors
"""

import tensorflow as tf
from tensorflow.keras import layers, Model, Sequential
from tensorflow.keras.regularizers import l2
from typing import Tuple, Optional, List


# =============================================================================
# CONFIGURATION
# =============================================================================

# Default character classes (can be customized)
DEFAULT_NUM_CLASSES = 62  # a-z (26) + 0-9 (10) + common special chars


# =============================================================================
# BUILDING BLOCKS
# =============================================================================

def conv_block(
    filters: int,
    kernel_size: int = 3,
    strides: int = 1,
    padding: str = 'same',
    activation: str = 'relu',
    use_bn: bool = True,
    dropout_rate: float = 0.0,
    l2_reg: float = 0.0,
    name: Optional[str] = None
) -> Sequential:
    """
    Create a convolutional block with optional batch norm and dropout.
    
    Block structure: Conv2D -> BatchNorm (optional) -> Activation -> Dropout (optional)
    
    Args:
        filters: Number of convolution filters
        kernel_size: Size of convolution kernel
        strides: Convolution stride
        padding: Padding mode ('same' or 'valid')
        activation: Activation function
        use_bn: Use batch normalization
        dropout_rate: Dropout rate (0 = no dropout)
        l2_reg: L2 regularization factor
        name: Block name prefix
        
    Returns:
        Sequential model representing the block
    """
    block_layers = []
    
    # Convolution
    block_layers.append(
        layers.Conv2D(
            filters,
            kernel_size,
            strides=strides,
            padding=padding,
            kernel_regularizer=l2(l2_reg) if l2_reg > 0 else None,
            name=f'{name}_conv' if name else None
        )
    )
    
    # Batch normalization
    if use_bn:
        block_layers.append(
            layers.BatchNormalization(name=f'{name}_bn' if name else None)
        )
    
    # Activation
    block_layers.append(
        layers.Activation(activation, name=f'{name}_act' if name else None)
    )
    
    # Dropout
    if dropout_rate > 0:
        block_layers.append(
            layers.Dropout(dropout_rate, name=f'{name}_dropout' if name else None)
        )
    
    return Sequential(block_layers, name=name)


def residual_block(
    filters: int,
    kernel_size: int = 3,
    use_bn: bool = True,
    l2_reg: float = 0.0,
    name: Optional[str] = None
):
    """
    Create a residual block with skip connection.
    
    Args:
        filters: Number of filters
        kernel_size: Convolution kernel size
        use_bn: Use batch normalization
        l2_reg: L2 regularization
        name: Block name
        
    Returns:
        Function that applies the residual block
    """
    def block(x):
        # First conv
        residual = layers.Conv2D(
            filters, kernel_size, padding='same',
            kernel_regularizer=l2(l2_reg) if l2_reg > 0 else None,
            name=f'{name}_conv1' if name else None
        )(x)
        if use_bn:
            residual = layers.BatchNormalization(name=f'{name}_bn1' if name else None)(residual)
        residual = layers.Activation('relu', name=f'{name}_act1' if name else None)(residual)
        
        # Second conv
        residual = layers.Conv2D(
            filters, kernel_size, padding='same',
            kernel_regularizer=l2(l2_reg) if l2_reg > 0 else None,
            name=f'{name}_conv2' if name else None
        )(residual)
        if use_bn:
            residual = layers.BatchNormalization(name=f'{name}_bn2' if name else None)(residual)
        
        # Skip connection (adjust channels if needed)
        if x.shape[-1] != filters:
            x = layers.Conv2D(
                filters, 1, padding='same',
                name=f'{name}_skip' if name else None
            )(x)
        
        # Add and activate
        out = layers.Add(name=f'{name}_add' if name else None)([x, residual])
        out = layers.Activation('relu', name=f'{name}_act2' if name else None)(out)
        
        return out
    
    return block


# =============================================================================
# MODEL ARCHITECTURES
# =============================================================================

def create_simple_net(
    input_shape: Tuple[int, int, int] = (64, 64, 1),
    num_classes: int = DEFAULT_NUM_CLASSES,
    dropout_rate: float = 0.3
) -> Model:
    """
    Create a simple CNN for quick training and baseline.
    
    Architecture:
        Input -> Conv(32) -> MaxPool -> Conv(64) -> MaxPool -> 
        Flatten -> Dense(128) -> Dense(num_classes)
    
    Total parameters: ~50K
    
    Args:
        input_shape: Input image shape (height, width, channels)
        num_classes: Number of output classes
        dropout_rate: Dropout rate
        
    Returns:
        Keras Model
    """
    model = Sequential([
        # Input
        layers.Input(shape=input_shape),
        
        # Block 1
        layers.Conv2D(32, 3, padding='same', activation='relu'),
        layers.MaxPooling2D(2),
        layers.Dropout(dropout_rate * 0.5),
        
        # Block 2
        layers.Conv2D(64, 3, padding='same', activation='relu'),
        layers.MaxPooling2D(2),
        layers.Dropout(dropout_rate * 0.5),
        
        # Dense
        layers.Flatten(),
        layers.Dense(128, activation='relu'),
        layers.Dropout(dropout_rate),
        layers.Dense(num_classes, activation='softmax')
    ], name='SimpleNet')
    
    return model


def create_handwriting_net(
    input_shape: Tuple[int, int, int] = (64, 64, 1),
    num_classes: int = DEFAULT_NUM_CLASSES,
    dropout_rate: float = 0.4,
    use_bn: bool = True,
    l2_reg: float = 1e-4
) -> Model:
    """
    Create the main handwriting recognition CNN.
    
    Architecture:
        Input -> Conv(32) -> Conv(32) -> MaxPool -> 
        Conv(64) -> Conv(64) -> MaxPool ->
        Conv(128) -> Conv(128) -> MaxPool ->
        GlobalAvgPool -> Dense(256) -> Dense(num_classes)
    
    Features:
        - Batch normalization for stable training
        - Progressive dropout for regularization
        - L2 regularization on weights
        - Global average pooling instead of flatten (reduces parameters)
    
    Total parameters: ~200K
    
    Args:
        input_shape: Input image shape
        num_classes: Number of output classes
        dropout_rate: Base dropout rate
        use_bn: Use batch normalization
        l2_reg: L2 regularization factor
        
    Returns:
        Keras Model
    """
    inputs = layers.Input(shape=input_shape, name='input')
    x = inputs
    
    # Block 1: 32 filters
    x = layers.Conv2D(32, 3, padding='same', kernel_regularizer=l2(l2_reg))(x)
    if use_bn:
        x = layers.BatchNormalization()(x)
    x = layers.Activation('relu')(x)
    
    x = layers.Conv2D(32, 3, padding='same', kernel_regularizer=l2(l2_reg))(x)
    if use_bn:
        x = layers.BatchNormalization()(x)
    x = layers.Activation('relu')(x)
    x = layers.MaxPooling2D(2)(x)
    x = layers.Dropout(dropout_rate * 0.25)(x)
    
    # Block 2: 64 filters
    x = layers.Conv2D(64, 3, padding='same', kernel_regularizer=l2(l2_reg))(x)
    if use_bn:
        x = layers.BatchNormalization()(x)
    x = layers.Activation('relu')(x)
    
    x = layers.Conv2D(64, 3, padding='same', kernel_regularizer=l2(l2_reg))(x)
    if use_bn:
        x = layers.BatchNormalization()(x)
    x = layers.Activation('relu')(x)
    x = layers.MaxPooling2D(2)(x)
    x = layers.Dropout(dropout_rate * 0.5)(x)
    
    # Block 3: 128 filters
    x = layers.Conv2D(128, 3, padding='same', kernel_regularizer=l2(l2_reg))(x)
    if use_bn:
        x = layers.BatchNormalization()(x)
    x = layers.Activation('relu')(x)
    
    x = layers.Conv2D(128, 3, padding='same', kernel_regularizer=l2(l2_reg))(x)
    if use_bn:
        x = layers.BatchNormalization()(x)
    x = layers.Activation('relu')(x)
    x = layers.MaxPooling2D(2)(x)
    x = layers.Dropout(dropout_rate * 0.75)(x)
    
    # Classification head
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(256, kernel_regularizer=l2(l2_reg))(x)
    if use_bn:
        x = layers.BatchNormalization()(x)
    x = layers.Activation('relu')(x)
    x = layers.Dropout(dropout_rate)(x)
    
    outputs = layers.Dense(num_classes, activation='softmax', name='output')(x)
    
    model = Model(inputs, outputs, name='HandwritingNet')
    return model


def create_residual_net(
    input_shape: Tuple[int, int, int] = (64, 64, 1),
    num_classes: int = DEFAULT_NUM_CLASSES,
    dropout_rate: float = 0.4,
    use_bn: bool = True,
    l2_reg: float = 1e-4
) -> Model:
    """
    Create a deeper CNN with residual connections.
    
    Architecture:
        Input -> Conv(32) -> ResBlock(32) -> MaxPool ->
        ResBlock(64) -> MaxPool -> ResBlock(128) -> MaxPool ->
        GlobalAvgPool -> Dense(256) -> Dense(num_classes)
    
    Features:
        - Residual connections for better gradient flow
        - Suitable for more complex character sets
        - Better for larger datasets
    
    Total parameters: ~500K
    
    Args:
        input_shape: Input image shape
        num_classes: Number of output classes
        dropout_rate: Dropout rate
        use_bn: Use batch normalization
        l2_reg: L2 regularization factor
        
    Returns:
        Keras Model
    """
    inputs = layers.Input(shape=input_shape, name='input')
    
    # Initial convolution
    x = layers.Conv2D(32, 3, padding='same', kernel_regularizer=l2(l2_reg))(inputs)
    if use_bn:
        x = layers.BatchNormalization()(x)
    x = layers.Activation('relu')(x)
    
    # Residual blocks with progressive filters
    x = residual_block(32, use_bn=use_bn, l2_reg=l2_reg, name='res1')(x)
    x = layers.MaxPooling2D(2)(x)
    x = layers.Dropout(dropout_rate * 0.25)(x)
    
    x = residual_block(64, use_bn=use_bn, l2_reg=l2_reg, name='res2')(x)
    x = residual_block(64, use_bn=use_bn, l2_reg=l2_reg, name='res3')(x)
    x = layers.MaxPooling2D(2)(x)
    x = layers.Dropout(dropout_rate * 0.5)(x)
    
    x = residual_block(128, use_bn=use_bn, l2_reg=l2_reg, name='res4')(x)
    x = residual_block(128, use_bn=use_bn, l2_reg=l2_reg, name='res5')(x)
    x = layers.MaxPooling2D(2)(x)
    x = layers.Dropout(dropout_rate * 0.75)(x)
    
    # Classification head
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(256, kernel_regularizer=l2(l2_reg))(x)
    if use_bn:
        x = layers.BatchNormalization()(x)
    x = layers.Activation('relu')(x)
    x = layers.Dropout(dropout_rate)(x)
    
    outputs = layers.Dense(num_classes, activation='softmax', name='output')(x)
    
    model = Model(inputs, outputs, name='ResidualNet')
    return model


# =============================================================================
# MODEL FACTORY
# =============================================================================

AVAILABLE_MODELS = {
    'simple': create_simple_net,
    'handwriting': create_handwriting_net,
    'residual': create_residual_net,
}


def create_model(
    model_name: str = 'handwriting',
    input_shape: Tuple[int, int, int] = (64, 64, 1),
    num_classes: int = DEFAULT_NUM_CLASSES,
    **kwargs
) -> Model:
    """
    Factory function to create a model by name.
    
    Args:
        model_name: One of 'simple', 'handwriting', 'residual'
        input_shape: Input image shape
        num_classes: Number of output classes
        **kwargs: Additional model-specific arguments
        
    Returns:
        Keras Model
    """
    if model_name not in AVAILABLE_MODELS:
        raise ValueError(
            f"Unknown model: {model_name}. "
            f"Available: {list(AVAILABLE_MODELS.keys())}"
        )
    
    return AVAILABLE_MODELS[model_name](
        input_shape=input_shape,
        num_classes=num_classes,
        **kwargs
    )


def compile_model(
    model: Model,
    learning_rate: float = 1e-3,
    optimizer: str = 'adam',
    label_smoothing: float = 0.1
) -> Model:
    """
    Compile a model with optimizer and loss.
    
    Args:
        model: Keras model to compile
        learning_rate: Initial learning rate
        optimizer: Optimizer name ('adam', 'sgd', 'rmsprop')
        label_smoothing: Label smoothing for regularization
        
    Returns:
        Compiled model
    """
    # Create optimizer
    if optimizer.lower() == 'adam':
        optimizer_instance = tf.keras.optimizers.Adam(learning_rate=learning_rate)
    elif optimizer.lower() == 'sgd':
        optimizer_instance = tf.keras.optimizers.SGD(
            learning_rate=learning_rate, 
            momentum=0.9, 
            nesterov=True
        )
    elif optimizer.lower() == 'rmsprop':
        optimizer_instance = tf.keras.optimizers.RMSprop(learning_rate=learning_rate)
    else:
        raise ValueError(f"Unknown optimizer: {optimizer}")
    
    # Loss with label smoothing
    loss = tf.keras.losses.CategoricalCrossentropy(
        label_smoothing=label_smoothing
    )
    
    # Compile
    model.compile(
        optimizer=optimizer_instance,
        loss=loss,
        metrics=[
            'accuracy',
            tf.keras.metrics.TopKCategoricalAccuracy(k=3, name='top3_accuracy'),
            tf.keras.metrics.TopKCategoricalAccuracy(k=5, name='top5_accuracy'),
        ]
    )
    
    return model


def get_model_summary(model: Model) -> str:
    """Get model summary as string."""
    lines = []
    model.summary(print_fn=lambda x: lines.append(x))
    return '\n'.join(lines)


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("HANDWRITING RECOGNITION MODELS")
    print("=" * 60)
    print()
    
    # Display available models
    for name in AVAILABLE_MODELS:
        model = create_model(name, num_classes=62)
        params = model.count_params()
        print(f"[{name.upper()}]")
        print(f"  Parameters: {params:,}")
        print()
    
    # Show detailed summary for main model
    print("-" * 60)
    print("HandwritingNet Architecture (Recommended)")
    print("-" * 60)
    model = create_model('handwriting', num_classes=62)
    model.summary()
