"""
Tests for the ``replace_existing`` upload semantics.

When the client sets ``replace_existing`` we must clear every per-character
folder under the user's raw directory before writing the new batch so a
glyph deleted on the client cannot leak into the next training run.
"""

from pathlib import Path

from src.api import _clear_user_sample_folders


def test_clear_user_sample_folders_removes_subdirectories(tmp_path: Path) -> None:
    user_dir = tmp_path / "alice"
    (user_dir / "a").mkdir(parents=True)
    (user_dir / "a" / "a.png").write_bytes(b"png")
    (user_dir / "b").mkdir()
    (user_dir / "b" / "b.png").write_bytes(b"png")

    _clear_user_sample_folders(user_dir)

    assert user_dir.exists()
    assert list(user_dir.iterdir()) == []


def test_clear_user_sample_folders_preserves_root_files(tmp_path: Path) -> None:
    user_dir = tmp_path / "alice"
    user_dir.mkdir()
    (user_dir / "a").mkdir()
    (user_dir / "a" / "a.png").write_bytes(b"png")
    keepsake = user_dir / "metadata.json"
    keepsake.write_text("{}")

    _clear_user_sample_folders(user_dir)

    assert keepsake.exists()
    assert not (user_dir / "a").exists()


def test_clear_user_sample_folders_missing_dir_is_noop(tmp_path: Path) -> None:
    # Must not raise when the user has never uploaded before.
    _clear_user_sample_folders(tmp_path / "nobody")
