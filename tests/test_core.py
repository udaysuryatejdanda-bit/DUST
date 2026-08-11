from dust_core.core import DUSTCore


def test_dust_core_status():
    dust = DUSTCore()

    assert dust.status() == "DUST core is operational."