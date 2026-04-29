"""
Tests for ``validate_username`` and path-traversal safety on API endpoints.
"""

import pytest

from src.api import validate_username


class TestValidateUsername:
    """Pure unit tests for the validation helper."""

    @pytest.mark.parametrize("username", [
        "alice",
        "Alice",
        "alice_2",
        "alice-2",
        "Alice Smith",
        "user_with-mixed_chars 42",
        "a",
        "A" * 64,
    ])
    def test_accepts_valid_usernames(self, username: str) -> None:
        is_valid, error = validate_username(username)
        assert is_valid is True
        assert error is None

    @pytest.mark.parametrize("username,reason", [
        (None, "none"),
        ("", "empty"),
        ("   ", "whitespace only"),
        ("a" * 65, "too long"),
        ("../etc/passwd", "path traversal"),
        ("alice/../bob", "path traversal"),
        ("alice/bob", "forward slash"),
        ("alice\\bob", "backslash"),
        ("alice:bob", "colon"),
        ("alice*bob", "asterisk"),
        ("alice?bob", "question mark"),
        ("alice|bob", "pipe"),
        ("alice<bob>", "angle brackets"),
        ("alice\nbob", "newline"),
        ("alice\tbob", "tab"),
        ("alice;rm -rf /", "command injection"),
        ("alice@example.com", "at sign"),
        ("alice.txt", "dot"),
    ])
    def test_rejects_unsafe_usernames(self, username, reason: str) -> None:
        is_valid, error = validate_username(username)
        assert is_valid is False, f"expected rejection for {reason!r}"
        assert error is not None and isinstance(error, str)

    def test_strips_surrounding_whitespace_for_validation(self) -> None:
        # Leading/trailing whitespace is permitted; the caller is expected to
        # strip the validated value before using it on disk.
        is_valid, error = validate_username("  alice  ")
        assert is_valid is True
        assert error is None
