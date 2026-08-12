from dust_core.windows_platform import WindowsPlatform


def test_windows_platform_name():
    platform = WindowsPlatform()

    assert platform.get_platform_name() == "Windows"