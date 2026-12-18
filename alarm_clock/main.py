"""Application entry point."""

import logging

from .cli import AlarmCLI


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    AlarmCLI().run()


if __name__ == "__main__":
    main()
