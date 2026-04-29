"""
Tests for inference-time preprocessing parity with training preprocessing.

The inference pipeline must apply the same aspect-ratio-preserving
center-and-pad transform that :mod:`src.dataset_generator` applies during
training, otherwise tall or narrow characters will be distorted relative to
the training distribution and accuracy will silently degrade.
"""

from unittest.mock import MagicMock, patch

import numpy as np

from src.augmentation import center_and_pad


def _build_tall_thin_glyph() -> np.ndarray:
    """Render a 80x20 glyph (taller than wide) on a white background."""
    image = np.full((80, 20), 255, dtype=np.uint8)
    image[10:70, 8:12] = 0
    return image


class TestPreprocessingParity:
    def test_preprocess_uses_center_and_pad(self) -> None:
        # Patch the model load path so we can construct the recognizer
        # without TensorFlow weights on disk.
        with patch("src.inference.tf.keras.models.load_model") as load_model_mock, \
                patch.object(
                    __import__("src.inference", fromlist=["HandwritingRecognizer"]).HandwritingRecognizer,
                    "_load_labels",
                    return_value=({}, {}),
                ):
            fake_model = MagicMock()
            fake_model.output_shape = (None, 10)
            load_model_mock.return_value = fake_model

            from src.inference import HandwritingRecognizer
            recognizer = HandwritingRecognizer(
                model_path="unused",
                labels_path="unused",
                image_size=(64, 64),
                grayscale=True,
            )

        glyph = _build_tall_thin_glyph()
        processed = recognizer.preprocess(glyph)

        # Expect (H, W, C) of (64, 64, 1), values in [0, 1].
        assert processed.shape == (64, 64, 1)
        assert processed.dtype == np.float32
        assert 0.0 <= processed.min() <= processed.max() <= 1.0

        # Compare against center_and_pad applied directly: the resulting
        # arrays must match (modulo the channel axis and float scaling).
        expected = center_and_pad(glyph, (64, 64), background_color=255)
        expected = np.expand_dims(expected, axis=-1).astype(np.float32) / 255.0
        assert np.allclose(processed, expected)
