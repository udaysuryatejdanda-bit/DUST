from dust_core.bootstrap import create_dust


def test_create_dust():
    dust = create_dust()

    assert dust.status() == "DUST core is operational."
    assert dust.platform_name() == "Windows"