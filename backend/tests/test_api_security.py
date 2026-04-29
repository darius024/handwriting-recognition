"""
Tests for ``validate_username`` and path-traversal safety on API endpoints.
"""

import os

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


class TestDecodeBase64Image:
    """Image decoder must reject malformed and oversized payloads."""

    def test_rejects_empty_payload(self) -> None:
        from src.api import decode_base64_image

        with pytest.raises(ValueError):
            decode_base64_image('')

    def test_rejects_non_string_payload(self) -> None:
        from src.api import decode_base64_image

        with pytest.raises(ValueError):
            decode_base64_image(None)  # type: ignore[arg-type]

    def test_rejects_payload_that_is_not_a_decodable_image(self) -> None:
        import base64

        from src.api import decode_base64_image

        # Valid base64 of plain text \u2192 OpenCV cannot decode it as an image.
        payload = base64.b64encode(b'not actually an image').decode('ascii')
        with pytest.raises(ValueError):
            decode_base64_image(payload)

    def test_rejects_oversized_payload(self, monkeypatch) -> None:
        import base64

        import src.api as api_module
        from src.api import decode_base64_image

        monkeypatch.setattr(api_module, '_MAX_DECODED_IMAGE_BYTES', 16)
        oversized = base64.b64encode(b'x' * 64).decode('ascii')

        with pytest.raises(ValueError):
            decode_base64_image(oversized)


class TestServerDefaults:
    def test_run_server_default_host_is_loopback(self) -> None:
        import inspect

        from src.api import run_server

        signature = inspect.signature(run_server)
        assert signature.parameters['host'].default == '127.0.0.1'
