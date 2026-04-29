"""
Tests for the YAML round-trip of :mod:`src.config`.

These tests verify that ``save_config`` and ``load_config`` are inverses
and that the nested dataclass structure is fully preserved.
"""

from pathlib import Path

import pytest

from src.config import (
    AugmentationConfig,
    Config,
    DatasetConfig,
    ImageConfig,
    ModelConfig,
    TrainingConfig,
    get_default_config,
    get_quick_training_config,
    load_config,
    save_config,
)


class TestConfigRoundTrip:
    @pytest.mark.parametrize("factory", [
        get_default_config,
        get_quick_training_config,
    ])
    def test_yaml_round_trip_preserves_values(
        self, factory, tmp_path: Path
    ) -> None:
        config = factory()
        yaml_path = tmp_path / "config.yaml"

        save_config(config, str(yaml_path))
        loaded = load_config(str(yaml_path))

        assert loaded.training.epochs == config.training.epochs
        assert loaded.training.batch_size == config.training.batch_size
        assert loaded.training.learning_rate == config.training.learning_rate
        assert loaded.training.model.architecture == config.training.model.architecture
        assert loaded.dataset.samples_per_char == config.dataset.samples_per_char
        assert tuple(loaded.dataset.image.target_size) == tuple(
            config.dataset.image.target_size
        )

    def test_nested_dataclasses_are_reconstructed(self, tmp_path: Path) -> None:
        config = Config(
            dataset=DatasetConfig(
                samples_per_char=123,
                image=ImageConfig(target_size=(32, 32), grayscale=False),
                augmentation=AugmentationConfig(rotation_range=(-5.0, 5.0)),
            ),
            training=TrainingConfig(
                epochs=7,
                model=ModelConfig(architecture='simple', dropout_rate=0.25),
            ),
        )

        yaml_path = tmp_path / "config.yaml"
        save_config(config, str(yaml_path))
        loaded = load_config(str(yaml_path))

        assert isinstance(loaded.dataset, DatasetConfig)
        assert isinstance(loaded.dataset.image, ImageConfig)
        assert isinstance(loaded.dataset.augmentation, AugmentationConfig)
        assert isinstance(loaded.training, TrainingConfig)
        assert isinstance(loaded.training.model, ModelConfig)

        assert loaded.dataset.samples_per_char == 123
        assert loaded.dataset.image.grayscale is False
        assert tuple(loaded.dataset.image.target_size) == (32, 32)
        assert tuple(loaded.dataset.augmentation.rotation_range) == (-5.0, 5.0)
        assert loaded.training.epochs == 7
        assert loaded.training.model.architecture == 'simple'
        assert loaded.training.model.dropout_rate == 0.25
