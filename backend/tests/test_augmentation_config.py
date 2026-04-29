"""Tests for ``AugmentationConfig`` and the dual-mode constructor of
``HandwritingAugmenter``.

These tests pin down two things:

1. The dataclass defaults match the historical kwargs defaults of
   ``HandwritingAugmenter``. If anyone changes one without updating the
   other, the test fails fast.
2. Passing a config object, passing kwargs, or mixing the two produces
   the same set of public attributes on the resulting augmenter (with
   kwargs overriding config fields).
"""

import sys
from pathlib import Path

import pytest

# Make the backend ``src`` package importable from tests.
BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

cv2 = pytest.importorskip("cv2")
np = pytest.importorskip("numpy")
scipy = pytest.importorskip("scipy")

from src.augmentation import AugmentationConfig, HandwritingAugmenter  # noqa: E402


PUBLIC_ATTRIBUTES = (
    "target_size",
    "rotation_range",
    "shear_range",
    "scale_range",
    "translate_range",
    "elastic_alpha",
    "elastic_sigma",
    "background_color",
    "p_rotation",
    "p_shear",
    "p_scale",
    "p_translate",
    "p_elastic",
    "p_thickness",
    "p_noise",
    "p_blur",
    "p_brightness",
    "p_contrast",
    "p_invert",
)


def _attribute_snapshot(augmenter: HandwritingAugmenter) -> dict:
    return {name: getattr(augmenter, name) for name in PUBLIC_ATTRIBUTES}


class TestAugmentationConfigDefaults:
    """The dataclass defaults must match the legacy keyword defaults."""

    def test_default_config_matches_default_augmenter(self):
        from_config = HandwritingAugmenter(AugmentationConfig())
        from_kwargs = HandwritingAugmenter()
        assert _attribute_snapshot(from_config) == _attribute_snapshot(from_kwargs)


class TestConstructorOverrides:
    def test_kwargs_override_config_fields(self):
        config = AugmentationConfig(p_rotation=0.1, p_blur=0.9)
        augmenter = HandwritingAugmenter(config, p_rotation=0.5)
        # Kwarg wins over the config value for p_rotation.
        assert augmenter.p_rotation == 0.5
        # Config value preserved when no override is given.
        assert augmenter.p_blur == 0.9

    def test_config_round_trip(self):
        config = AugmentationConfig(target_size=(48, 48), p_invert=0.25)
        augmenter = HandwritingAugmenter(config)
        assert augmenter.target_size == (48, 48)
        assert augmenter.p_invert == 0.25
        assert augmenter.config is config

    def test_legacy_kwargs_only_still_works(self):
        augmenter = HandwritingAugmenter(target_size=(32, 32), p_noise=0.0)
        assert augmenter.target_size == (32, 32)
        assert augmenter.p_noise == 0.0
