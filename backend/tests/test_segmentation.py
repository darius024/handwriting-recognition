"""
Tests for the consolidated character segmentation pipeline.

Both :func:`src.inference.segment_characters` and
:func:`src.utils.extract_characters_from_line` must operate on the same
underlying logic so the inference path and any utility scripts agree on
segmentation output.
"""

import numpy as np
import cv2

from src.inference import segment_characters
from src.utils import extract_characters_from_line


def _build_three_letter_strip() -> np.ndarray:
    """Render a white strip with three black blobs spaced apart."""
    image = np.full((40, 200), 255, dtype=np.uint8)
    cv2.rectangle(image, (10, 10), (30, 30), 0, thickness=-1)
    cv2.rectangle(image, (60, 10), (80, 30), 0, thickness=-1)
    cv2.rectangle(image, (110, 10), (130, 30), 0, thickness=-1)
    return image


class TestSegmentationConsolidation:
    def test_inference_wrapper_delegates_to_utils(self) -> None:
        image = _build_three_letter_strip()

        from_utils = extract_characters_from_line(image, padding=2)
        from_inference = segment_characters(image, padding=2)

        assert len(from_utils) == len(from_inference) == 3
        for (utils_crop, utils_box), (inf_crop, inf_box) in zip(
            from_utils, from_inference
        ):
            assert utils_box == inf_box
            assert utils_crop.shape == inf_crop.shape
            assert np.array_equal(utils_crop, inf_crop)

    def test_default_padding_zero_in_utils(self) -> None:
        image = _build_three_letter_strip()
        crops = extract_characters_from_line(image)
        # Without padding, every crop must equal the bounding rectangle.
        for crop, (_, _, width, height) in crops:
            assert crop.shape[:2] == (height, width)

    def test_inference_default_padding_two(self) -> None:
        image = _build_three_letter_strip()
        crops = segment_characters(image)
        # With the inference default, crops are at most 4 pixels larger than
        # the raw bounding rect (2 pixels each side).
        for crop, (_, _, width, height) in crops:
            assert crop.shape[0] >= height
            assert crop.shape[1] >= width
            assert crop.shape[0] <= height + 4
            assert crop.shape[1] <= width + 4

    def test_results_sorted_left_to_right(self) -> None:
        image = _build_three_letter_strip()
        crops = segment_characters(image)
        x_positions = [box[0] for _, box in crops]
        assert x_positions == sorted(x_positions)
