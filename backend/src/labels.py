"""
Canonical character ↔ label codec for the handwriting pipeline.

Three lookups live here:

* :data:`FOLDER_TO_LABEL` — maps the raw on-disk sample folder name to the
  label string used for training. The folder layout is produced by the
  frontend's ``CharacterInput`` form and is therefore the source of truth.
* :data:`LABEL_TO_CHAR` — maps a label back to the displayable character so
  the inference results and the text-to-handwriting renderer can both
  speak in human-readable strings.
* :data:`CHAR_TO_FOLDER` — maps a typed character to the folder name from
  which to draw glyphs when synthesizing handwriting. Some characters do
  not have their own folder (the frontend does not collect samples for
  ``'``, ``,``, ``\\`` etc.); for those the codec falls back to a visually
  similar folder so generation still produces output.

This module is the single source of truth: ``dataset_generator`` and
``text_to_handwriting`` re-export these tables and helpers rather than
defining their own.
"""

from __future__ import annotations

from typing import Dict


# ---------------------------------------------------------------------------
# Folder → label
# ---------------------------------------------------------------------------

FOLDER_TO_LABEL: Dict[str, str] = {
    # Lowercase letters - direct mapping
    'a': 'a', 'b': 'b', 'c': 'c', 'd': 'd', 'e': 'e', 'f': 'f', 'g': 'g',
    'h': 'h', 'i': 'i', 'j': 'j', 'k': 'k', 'l': 'l', 'm': 'm', 'n': 'n',
    'o': 'o', 'p': 'p', 'q': 'q', 'r': 'r', 's': 's', 't': 't', 'u': 'u',
    'v': 'v', 'w': 'w', 'x': 'x', 'y': 'y', 'z': 'z',

    # Digits - direct mapping
    '0': '0', '1': '1', '2': '2', '3': '3', '4': '4',
    '5': '5', '6': '6', '7': '7', '8': '8', '9': '9',

    # Special characters - readable folder names
    'exclamation': 'exclamation',
    'quote': 'quote',
    'hashtag': 'hashtag',
    'dollar': 'dollar',
    'at': 'at',
    'percent': 'percent',
    'asterisk': 'asterisk',
    'slash': 'slash',
    'plus': 'plus',
    'dash': 'dash',
    'period': 'period',
    'colon': 'colon',
    'semicolon': 'semicolon',
    'question': 'question',
    'less': 'less',
    'greater': 'greater',
    'equals': 'equals',
    'caret': 'caret',
    'lparen': 'lparen',
    'rparen': 'rparen',
    'lbracket': 'lbracket',
    'rbracket': 'rbracket',
    'lbrace': 'lbrace',
    'rbrace': 'rbrace',
    'underscore': 'underscore',
    'backslash': 'backslash',
    'ampersand': 'ampersand',
    'comma': 'comma',
    'apostrophe': 'apostrophe',
}


# ---------------------------------------------------------------------------
# Label → display character
# ---------------------------------------------------------------------------

LABEL_TO_CHAR: Dict[str, str] = {
    'exclamation': '!',
    'quote': '"',
    'hashtag': '#',
    'dollar': '$',
    'at': '@',
    'percent': '%',
    'asterisk': '*',
    'slash': '/',
    'plus': '+',
    'dash': '-',
    'period': '.',
    'colon': ':',
    'semicolon': ';',
    'question': '?',
    'less': '<',
    'greater': '>',
    'equals': '=',
    'caret': '^',
    'lparen': '(',
    'rparen': ')',
    'lbracket': '[',
    'rbracket': ']',
    'lbrace': '{',
    'rbrace': '}',
    'underscore': '_',
    'backslash': '\\',
    'ampersand': '&',
    'comma': ',',
    'apostrophe': "'",
}


# ---------------------------------------------------------------------------
# Typed character → folder (with fallbacks for characters the frontend does
# not collect samples for)
# ---------------------------------------------------------------------------

CHAR_TO_FOLDER: Dict[str, str] = {
    # Lowercase letters - direct mapping
    **{chr(code): chr(code) for code in range(ord('a'), ord('z') + 1)},

    # Digits - direct mapping
    **{str(digit): str(digit) for digit in range(10)},

    # Special characters - readable folder names. Where the frontend does
    # not collect a dedicated folder we fall back to a visually similar one.
    '!': 'exclamation',
    '"': 'quote',
    "'": 'quote',          # no apostrophe folder collected by the frontend
    '#': 'hashtag',
    '$': 'dollar',
    '@': 'at',
    '%': 'percent',
    '*': 'asterisk',
    '/': 'slash',
    '\\': 'slash',         # no backslash folder collected by the frontend
    '+': 'plus',
    '-': 'dash',
    '.': 'period',
    ',': 'period',         # no comma folder collected by the frontend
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


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def normalize_label(folder_name: str) -> str:
    """Normalize a folder name to a standard label, preserving unknowns."""
    if folder_name in FOLDER_TO_LABEL:
        return FOLDER_TO_LABEL[folder_name]

    lowered = folder_name.lower()
    if lowered in FOLDER_TO_LABEL:
        return FOLDER_TO_LABEL[lowered]

    return folder_name


def get_display_char(label: str) -> str:
    """Return the human-readable character for a label, or the label itself."""
    return LABEL_TO_CHAR.get(label, label)


__all__ = [
    'FOLDER_TO_LABEL',
    'LABEL_TO_CHAR',
    'CHAR_TO_FOLDER',
    'normalize_label',
    'get_display_char',
]
