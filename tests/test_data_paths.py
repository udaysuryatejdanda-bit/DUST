from pathlib import Path

from dust_core.data_paths import DUSTDataPaths


def test_dust_data_paths(tmp_path: Path):
    paths = DUSTDataPaths(tmp_path)

    assert paths.root == tmp_path
    assert paths.ownership_file == tmp_path / "ownership.json"
    assert paths.memory_directory == tmp_path / "memory"


def test_dust_data_paths_do_not_create_files_automatically(
    tmp_path: Path,
):
    paths = DUSTDataPaths(tmp_path)

    assert not paths.ownership_file.exists()
    assert not paths.memory_directory.exists()

def test_dust_data_paths_include_memory_storage(tmp_path):
    paths = DUSTDataPaths(tmp_path)

    assert (
        paths.conversation_memory_file
        == tmp_path
        / "conversation_memory"
        / "conversation_memories.json"
    )

    assert (
        paths.consolidation_ledger_file
        == tmp_path
        / "consolidation_ledger.json"
    )

def test_embedding_paths(tmp_path: Path):
    paths = DUSTDataPaths(tmp_path)

    assert (
        paths.embedding_directory
        == tmp_path / "embeddings"
    )

    assert (
        paths.embedding_file
        == tmp_path
        / "embeddings"
        / "memory_embeddings.json"
    )