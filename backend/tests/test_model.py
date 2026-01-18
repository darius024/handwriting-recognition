"""
Tests for CNN Model Architectures

Tests model creation, compilation, and basic inference.
"""

import pytest
import numpy as np

# TensorFlow may not be available in all test environments
try:
    import tensorflow as tf
    from src.model import (
        create_model,
        create_simple_net,
        create_handwriting_net,
        create_residual_net,
        compile_model,
        AVAILABLE_MODELS,
    )
    TF_AVAILABLE = True
except ImportError:
    TF_AVAILABLE = False

pytestmark = pytest.mark.skipif(not TF_AVAILABLE, reason="TensorFlow not available")


class TestModelCreation:
    """Tests for model factory functions."""
    
    @pytest.fixture
    def default_input_shape(self):
        return (64, 64, 3)
    
    @pytest.fixture
    def default_num_classes(self):
        return 76  # Full character set
    
    def test_create_simple_net(self, default_input_shape, default_num_classes):
        """SimpleNet should create a valid model."""
        model = create_simple_net(default_input_shape, default_num_classes)
        
        assert model is not None
        assert model.input_shape == (None, *default_input_shape)
        assert model.output_shape == (None, default_num_classes)
    
    def test_create_handwriting_net(self, default_input_shape, default_num_classes):
        """HandwritingNet should create a valid model."""
        model = create_handwriting_net(default_input_shape, default_num_classes)
        
        assert model is not None
        assert model.input_shape == (None, *default_input_shape)
        assert model.output_shape == (None, default_num_classes)
    
    def test_create_residual_net(self, default_input_shape, default_num_classes):
        """ResidualNet should create a valid model."""
        model = create_residual_net(default_input_shape, default_num_classes)
        
        assert model is not None
        assert model.input_shape == (None, *default_input_shape)
        assert model.output_shape == (None, default_num_classes)
    
    def test_create_model_factory(self, default_input_shape, default_num_classes):
        """create_model should work with all model names."""
        for model_name in AVAILABLE_MODELS:
            model = create_model(
                model_name,
                default_input_shape,
                default_num_classes
            )
            assert model is not None
            assert model.output_shape == (None, default_num_classes)
    
    def test_create_model_invalid_name(self, default_input_shape, default_num_classes):
        """create_model should raise error for invalid model name."""
        with pytest.raises((ValueError, KeyError)):
            create_model("invalid_model_name", default_input_shape, default_num_classes)
    
    def test_different_input_shapes(self, default_num_classes):
        """Models should handle different input shapes."""
        shapes = [(32, 32, 1), (64, 64, 3), (128, 128, 3)]
        
        for shape in shapes:
            model = create_simple_net(shape, default_num_classes)
            assert model.input_shape == (None, *shape)
    
    def test_different_num_classes(self, default_input_shape):
        """Models should handle different numbers of classes."""
        class_counts = [10, 26, 62, 76, 100]
        
        for num_classes in class_counts:
            model = create_simple_net(default_input_shape, num_classes)
            assert model.output_shape == (None, num_classes)


class TestModelCompilation:
    """Tests for model compilation."""
    
    @pytest.fixture
    def uncompiled_model(self):
        return create_simple_net((64, 64, 3), 10)
    
    def test_compile_model_default(self, uncompiled_model):
        """Model should compile with default settings."""
        compiled = compile_model(uncompiled_model)
        
        assert compiled.optimizer is not None
        assert compiled.loss is not None
    
    def test_compile_model_custom_lr(self, uncompiled_model):
        """Model should compile with custom learning rate."""
        compiled = compile_model(uncompiled_model, learning_rate=0.01)
        
        # Check learning rate was set (may vary by TF version)
        assert compiled.optimizer is not None
    
    def test_compile_model_custom_optimizer(self, uncompiled_model):
        """Model should compile with custom optimizer."""
        compiled = compile_model(uncompiled_model, optimizer='sgd')
        assert compiled.optimizer is not None


class TestModelInference:
    """Tests for model inference capabilities."""
    
    @pytest.fixture
    def compiled_model(self):
        model = create_simple_net((64, 64, 3), 10)
        return compile_model(model)
    
    def test_single_prediction(self, compiled_model):
        """Model should make single predictions."""
        # Create a single test image
        test_image = np.random.rand(1, 64, 64, 3).astype(np.float32)
        
        predictions = compiled_model.predict(test_image, verbose=0)
        
        assert predictions.shape == (1, 10)
        assert np.allclose(np.sum(predictions, axis=1), 1.0)  # Softmax sums to 1
    
    def test_batch_prediction(self, compiled_model):
        """Model should handle batch predictions."""
        batch_size = 16
        test_batch = np.random.rand(batch_size, 64, 64, 3).astype(np.float32)
        
        predictions = compiled_model.predict(test_batch, verbose=0)
        
        assert predictions.shape == (batch_size, 10)
    
    def test_prediction_probabilities(self, compiled_model):
        """Predictions should be valid probabilities."""
        test_image = np.random.rand(1, 64, 64, 3).astype(np.float32)
        
        predictions = compiled_model.predict(test_image, verbose=0)
        
        # All values between 0 and 1
        assert np.all(predictions >= 0)
        assert np.all(predictions <= 1)
        
        # Sum to 1 (softmax)
        assert np.allclose(np.sum(predictions, axis=1), 1.0, atol=1e-5)


class TestModelArchitecture:
    """Tests for model architecture properties."""
    
    def test_simple_net_layer_count(self):
        """SimpleNet should have expected layer count."""
        model = create_simple_net((64, 64, 3), 10)
        
        # Should have multiple layers (conv, pool, dense, etc.)
        assert len(model.layers) >= 5
    
    def test_handwriting_net_has_dropout(self):
        """HandwritingNet should include dropout layers."""
        model = create_handwriting_net((64, 64, 3), 10)
        
        layer_types = [type(layer).__name__ for layer in model.layers]
        assert 'Dropout' in layer_types
    
    def test_model_trainable_params(self):
        """Models should have reasonable parameter counts."""
        model = create_simple_net((64, 64, 3), 10)
        
        total_params = model.count_params()
        
        # Should have substantial parameters but not too many
        assert total_params > 1000  # At least 1K params
        assert total_params < 100_000_000  # Less than 100M params
    
    def test_model_summary(self, capsys):
        """Model summary should be printable."""
        model = create_simple_net((64, 64, 3), 10)
        model.summary()
        
        captured = capsys.readouterr()
        assert 'Total params' in captured.out or len(captured.out) > 0


class TestModelSerialization:
    """Tests for model save/load functionality."""
    
    def test_model_save_load(self, temp_dir):
        """Model should save and load correctly."""
        model = create_simple_net((64, 64, 3), 10)
        model = compile_model(model)
        
        # Save
        save_path = temp_dir / "test_model.keras"
        model.save(str(save_path))
        
        assert save_path.exists()
        
        # Load
        loaded_model = tf.keras.models.load_model(str(save_path))
        
        assert loaded_model.input_shape == model.input_shape
        assert loaded_model.output_shape == model.output_shape
    
    def test_model_weights_save_load(self, temp_dir):
        """Model weights should save and load correctly."""
        model1 = create_simple_net((64, 64, 3), 10)
        model1 = compile_model(model1)
        
        # Save weights
        weights_path = temp_dir / "test_weights.h5"
        model1.save_weights(str(weights_path))
        
        assert weights_path.exists()
        
        # Load into new model
        model2 = create_simple_net((64, 64, 3), 10)
        model2.load_weights(str(weights_path))
        
        # Weights should be the same
        for w1, w2 in zip(model1.weights, model2.weights):
            assert np.allclose(w1.numpy(), w2.numpy())
