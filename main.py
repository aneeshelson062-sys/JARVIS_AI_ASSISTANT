from pathlib import Path

from jarvis.core.application import Application


def main() -> None:
    app = Application(Path("data"))
    app.start()
    app.shutdown()


if __name__ == "__main__":
    main()