from dust_core.bootstrap import create_dust


def main() -> None:
    dust = create_dust()

    print(dust.status())
    print(f"Platform: {dust.platform_name()}")


if __name__ == "__main__":
    main()