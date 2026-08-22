from pathlib import Path

import pytest

from dust_core.creator_key import CreatorKey
from dust_core.creator_key_store import CreatorKeyStore


def test_creator_key_store_saves_and_loads(tmp_path: Path):
    path = tmp_path / "creator" / "creator_private_key.pem"
    store = CreatorKeyStore(path)

    creator_key = CreatorKey.generate()

    store.save(
        creator_key,
        b"test-password",
    )

    loaded = store.load(
        b"test-password"
    )

    original_public = creator_key.public_identity()
    loaded_public = loaded.public_identity()

    assert loaded_public == original_public
    assert path.exists()


def test_creator_key_store_rejects_wrong_password(
    tmp_path: Path,
):
    path = tmp_path / "creator_private_key.pem"
    store = CreatorKeyStore(path)

    store.save(
        CreatorKey.generate(),
        b"correct-password",
    )

    with pytest.raises(ValueError):
        store.load(b"wrong-password")


def test_creator_key_store_requires_password(
    tmp_path: Path,
):
    path = tmp_path / "creator_private_key.pem"
    store = CreatorKeyStore(path)

    creator_key = CreatorKey.generate()

    with pytest.raises(ValueError):
        store.save(
            creator_key,
            b"",
        )

    store.save(
        creator_key,
        b"correct-password",
    )

    with pytest.raises(ValueError):
        store.load(b"")


def test_creator_key_store_missing_key(
    tmp_path: Path,
):
    path = tmp_path / "missing.pem"
    store = CreatorKeyStore(path)

    with pytest.raises(FileNotFoundError):
        store.load(b"password")


def test_creator_key_store_delete(
    tmp_path: Path,
):
    path = tmp_path / "creator_private_key.pem"
    store = CreatorKeyStore(path)

    store.save(
        CreatorKey.generate(),
        b"password",
    )

    assert store.exists()
    assert store.delete()
    assert not store.exists()
    assert not store.delete()