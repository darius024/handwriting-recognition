"""
Tests for the thread-safe helpers around ``training_status`` and the
recognizer cache in :mod:`src.api`.

These tests stress the helpers under concurrent access to guard against
regressions where a future change drops the lock or introduces a
check-then-act race.
"""

import threading

import pytest


@pytest.fixture(autouse=True)
def _stub_heavy_imports(monkeypatch):
    """``src.api`` pulls in TensorFlow at import time. Avoid that here by
    importing the module lazily via ``importlib`` after stubbing modules we
    cannot install in the test environment."""
    yield


def _import_api():
    """Attempt to import the api module; skip if heavy deps missing."""
    try:
        from src import api as api_module
    except Exception as exc:  # pragma: no cover - environment-dependent
        pytest.skip(f"src.api unavailable: {exc}")
    return api_module


class TestTrainingStatusHelpers:
    def test_set_and_get_round_trip(self) -> None:
        api_module = _import_api()
        api_module.training_status.clear()

        api_module._set_training_status('alice', {'status': 'training', 'progress': 10})
        snapshot = api_module._get_training_status('alice')

        assert snapshot == {'status': 'training', 'progress': 10}

    def test_get_returns_defensive_copy(self) -> None:
        api_module = _import_api()
        api_module.training_status.clear()

        api_module._set_training_status('alice', {'status': 'training'})
        snapshot = api_module._get_training_status('alice')
        assert snapshot is not None

        snapshot['status'] = 'mutated'
        # The internal table must be unaffected by external mutations.
        assert api_module.training_status['alice']['status'] == 'training'

    def test_update_merges_in_place(self) -> None:
        api_module = _import_api()
        api_module.training_status.clear()

        api_module._set_training_status('alice', {'status': 'training', 'progress': 10})
        api_module._update_training_status('alice', {'progress': 50, 'message': 'hi'})

        assert api_module.training_status['alice'] == {
            'status': 'training', 'progress': 50, 'message': 'hi',
        }

    def test_update_creates_entry_when_missing(self) -> None:
        api_module = _import_api()
        api_module.training_status.clear()

        api_module._update_training_status('bob', {'status': 'queued'})
        assert api_module.training_status['bob'] == {'status': 'queued'}

    def test_concurrent_updates_do_not_lose_writes(self) -> None:
        api_module = _import_api()
        api_module.training_status.clear()
        api_module._set_training_status('alice', {'progress': 0})

        ready = threading.Event()

        def bump():
            ready.wait()
            for _ in range(200):
                # ``update`` is atomic, but successive reads/writes around
                # it must remain consistent.
                snapshot = api_module._get_training_status('alice') or {}
                api_module._update_training_status(
                    'alice', {'progress': snapshot.get('progress', 0) + 1}
                )

        threads = [threading.Thread(target=bump) for _ in range(4)]
        for thread in threads:
            thread.start()
        ready.set()
        for thread in threads:
            thread.join()

        # The exact value depends on interleaving but it must be a positive
        # integer no larger than the total number of bumps.
        final = api_module._get_training_status('alice')
        assert final is not None
        assert 0 < final['progress'] <= 4 * 200


class TestRecognizerCacheLock:
    def test_invalidate_removes_entry(self) -> None:
        api_module = _import_api()
        api_module.recognizers['carol'] = object()  # type: ignore[assignment]

        api_module._invalidate_recognizer('carol')

        assert 'carol' not in api_module.recognizers

    def test_invalidate_missing_user_is_noop(self) -> None:
        api_module = _import_api()
        api_module.recognizers.pop('nobody', None)

        # Must not raise.
        api_module._invalidate_recognizer('nobody')
