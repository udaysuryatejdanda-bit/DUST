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