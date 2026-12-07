from pathlib import Path

from jarvis.core.coordinator import Coordinator


class Application:
    """Manages the JARVIS application lifecycle."""

    def __init__(self, data_directory: Path) -> None:
        self.coordinator = Coordinator(data_directory)

    def start(self) -> None:
        print("JARVIS is starting...")

    def shutdown(self) -> None:
        print("JARVIS is shutting down...")

    def handle_message(self, message: str) -> str:
        return self.coordinator.handle_message(message)    