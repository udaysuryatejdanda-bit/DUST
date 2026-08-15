from dust_core.bootstrap import create_dust
from dust_core.cli import DUSTCLI
from dust_core.runtime import RuntimeState


def main() -> None:
    dust = create_dust()

    try:
        dust.start()
        cli = DUSTCLI(dust)
        cli.run()
    finally:
        if dust.state() == RuntimeState.RUNNING:
            dust.stop()


if __name__ == "__main__":
    main()