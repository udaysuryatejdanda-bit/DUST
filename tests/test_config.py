from dust_core.config import DUSTConfig


def test_default_config():
    config = DUSTConfig()

    assert config.name == "DUST"
    assert config.version == "0.1.0"
    assert config.debug is False