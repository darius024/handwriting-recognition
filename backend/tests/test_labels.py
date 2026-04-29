"""
Tests for the canonical character ↔ label codec in :mod:`src.labels`.

These tests guard against regressions where the codec falls out of sync
with itself (e.g. a label appearing in ``LABEL_TO_CHAR`` but not in
``FOLDER_TO_LABEL``) or where ``dataset_generator`` and
``text_to_handwriting`` re-define their own copies that drift apart.
"""

import string

from src import labels as labels_module
from src.dataset_generator import (
    FOLDER_TO_LABEL as DATASET_FOLDER_TO_LABEL,
    LABEL_TO_CHAR as DATASET_LABEL_TO_CHAR,
    normalize_label,
    get_display_char,
)
from src.text_to_handwriting import CHAR_TO_FOLDER, CHAR_TO_LABEL


class TestSingleSourceOfTruth:
    def test_dataset_generator_re_exports_canonical_tables(self) -> None:
        assert DATASET_FOLDER_TO_LABEL is labels_module.FOLDER_TO_LABEL
        assert DATASET_LABEL_TO_CHAR is labels_module.LABEL_TO_CHAR

    def test_text_to_handwriting_re_exports_canonical_table(self) -> None:
        assert CHAR_TO_FOLDER is labels_module.CHAR_TO_FOLDER
        assert CHAR_TO_LABEL is CHAR_TO_FOLDER


class TestRoundTripConsistency:
    def test_every_char_maps_to_a_known_folder(self) -> None:
        # Every folder referenced by CHAR_TO_FOLDER must exist in
        # FOLDER_TO_LABEL, otherwise generation could request a nonexistent
        # class.
        unknown = {
            char: folder
            for char, folder in labels_module.CHAR_TO_FOLDER.items()
            if folder not in labels_module.FOLDER_TO_LABEL
        }
        assert unknown == {}, f"CHAR_TO_FOLDER references unknown folders: {unknown}"

    def test_label_to_char_only_uses_known_labels(self) -> None:
        unknown = [
            label
            for label in labels_module.LABEL_TO_CHAR
            if label not in labels_module.FOLDER_TO_LABEL
        ]
        assert unknown == [], f"LABEL_TO_CHAR labels missing from FOLDER_TO_LABEL: {unknown}"

    def test_alphanumerics_are_identity_round_trip(self) -> None:
        for char in string.ascii_lowercase + string.digits:
            folder = labels_module.CHAR_TO_FOLDER[char]
            label = labels_module.FOLDER_TO_LABEL[folder]
            assert label == char
            # ``get_display_char`` falls back to the label itself for
            # alphanumerics, which is exactly the typed character.
            assert get_display_char(label) == char

    def test_special_character_round_trip_through_canonical_folders(self) -> None:
        # Characters whose folder is dedicated (no fallback collision) must
        # round-trip back to the same character via LABEL_TO_CHAR.
        dedicated = {
            '!': 'exclamation',
            '#': 'hashtag',
            '$': 'dollar',
            '@': 'at',
            '%': 'percent',
            '*': 'asterisk',
            '+': 'plus',
            '-': 'dash',
            '.': 'period',
            ':': 'colon',
            ';': 'semicolon',
            '?': 'question',
            '<': 'less',
            '>': 'greater',
            '=': 'equals',
            '^': 'caret',
            '(': 'lparen',
            ')': 'rparen',
            '[': 'lbracket',
            ']': 'rbracket',
            '{': 'lbrace',
            '}': 'rbrace',
            '_': 'underscore',
        }
        for char, expected_folder in dedicated.items():
            folder = labels_module.CHAR_TO_FOLDER[char]
            assert folder == expected_folder
            label = labels_module.FOLDER_TO_LABEL[folder]
            assert labels_module.LABEL_TO_CHAR[label] == char


class TestNormalizeLabel:
    def test_known_folder_returns_label(self) -> None:
        assert normalize_label('exclamation') == 'exclamation'
        assert normalize_label('a') == 'a'

    def test_uppercase_folder_normalises_to_lowercase(self) -> None:
        assert normalize_label('A') == 'a'

    def test_unknown_folder_returned_unchanged(self) -> None:
        assert normalize_label('something_new') == 'something_new'
