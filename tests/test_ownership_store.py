from pathlib import Path
from dust_core.data_paths import DUSTDataPaths
from dust_core.ownership import OwnershipState
from dust_core.ownership_store import OwnershipStore


def test_ownership_store_creates_new_installation(tmp_path: Path):
    path = tmp_path / "ownership.json"

    store = OwnershipStore(path)

    ownership = store.load_or_create()

    assert path.exists()
    assert ownership.creator.name == "D. UDAY SURYA TEJ"
    assert ownership.installation.primary_user is None
    assert (
        ownership.installation.state
        == OwnershipState.UNINITIALIZED
    )


def test_ownership_store_persists_primary_user(tmp_path: Path):
    path = tmp_path / "ownership.json"

    first_store = OwnershipStore(path)
    ownership = first_store.load_or_create()

    ownership.installation.confirm_primary_user(
        "D. UDAY SURYA TEJ"
    )

    first_store.save(ownership)

    second_store = OwnershipStore(path)
    loaded = second_store.load()

    assert loaded.creator.name == "D. UDAY SURYA TEJ"
    assert (
        loaded.installation.primary_user
        == "D. UDAY SURYA TEJ"
    )
    assert (
        loaded.installation.state
        == OwnershipState.INITIALIZED
    )


def test_ownership_store_preserves_installation_id(
    tmp_path: Path,
):
    path = tmp_path / "ownership.json"

    store = OwnershipStore(path)

    first = store.load_or_create()
    second = store.load()

    assert (
        first.installation.installation_id
        == second.installation.installation_id
    )


def test_ownership_store_rejects_missing_file(tmp_path: Path):
    path = tmp_path / "missing.json"

    store = OwnershipStore(path)

    try:
        store.load()
        assert False, "Expected FileNotFoundError"
    except FileNotFoundError:
        pass


def test_ownership_store_uses_data_paths(tmp_path):
    data_paths = DUSTDataPaths(tmp_path)

    store = OwnershipStore(data_paths=data_paths)

    assert store.path == tmp_path / "ownership.json"


def test_ownership_store_default_path_is_available():
    store = OwnershipStore()

    assert store.path.name == "ownership.json"