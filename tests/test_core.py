from dust_core.config import DUSTConfig
from dust_core.core import DUSTCore
from dust_core.windows_platform import WindowsPlatform


def test_dust_core_status():
    dust = DUSTCore(WindowsPlatform(), DUSTConfig())

    assert dust.status() == "DUST core is operational."


def test_dust_core_platform():
    dust = DUSTCore(WindowsPlatform(), DUSTConfig())

    assert dust.platform_name() == "Windows"