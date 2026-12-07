from jarvis.database.database import Database
from jarvis.database.memory_repository import MemoryRepository


class MemoryService:
    """Provides memory-related operations for JARVIS."""

    def __init__(self, database: Database) -> None:
        self.repository = MemoryRepository(database)

    def save_memory(
        self,
        memory_key: str,
        memory_value: str,
        category: str = "general",
    ) -> None:
        """Save a personal memory."""

        self.repository.save_memory(
            memory_key,
            memory_value,
            category,
        )

    def get_memory(self, memory_key: str) -> dict | None:
        """Retrieve a memory using its key."""

        return self.repository.get_memory(memory_key)

    def get_all_memories(self) -> list[dict]:
        """Retrieve all stored memories."""

        return self.repository.get_all_memories()

    def search_memories(self, search_text: str) -> list[dict]:
        """Search stored memories."""

        return self.repository.search_memories(search_text)

    def delete_memory(self, memory_key: str) -> bool:
        """Delete a memory using its key."""

        return self.repository.delete_memory(memory_key)