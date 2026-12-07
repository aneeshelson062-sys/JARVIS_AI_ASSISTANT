import re
from pathlib import Path

from jarvis.database.database import Database
from jarvis.database.conversation_repository import ConversationRepository
from jarvis.file_management.file_service import FileService
from jarvis.chatbot.chatbot_service import ChatbotService
from jarvis.memory.memory_service import MemoryService


class Coordinator:
    """Coordinates the main components of JARVIS."""

    def __init__(self, data_directory: Path) -> None:
        """Initialize JARVIS services and persistent storage."""

        self.data_directory = data_directory

        # Initialize file management.
        self.file_service = FileService(data_directory)

        # Initialize SQLite database.
        database_path = data_directory / "jarvis.db"
        self.database = Database(database_path)

        # Initialize conversation repository.
        self.conversation_repository = ConversationRepository(
            self.database
        )

        # Initialize memory service.
        self.memory_service = MemoryService(self.database)

        # Initialize chatbot.
        self.chatbot_service = ChatbotService()

        # Restore the latest conversation or create a new one.
        latest_conversation_id = (
            self.conversation_repository.get_latest_conversation_id()
        )

        if latest_conversation_id:
            self.conversation_id = latest_conversation_id
        else:
            self.conversation_id = (
                self.conversation_repository.create_conversation()
            )

    # --------------------------------------------------
    # File management
    # --------------------------------------------------

    def save_text(self, filename: str, content: str) -> Path:
        """Save text through the file service."""

        return self.file_service.save_text(filename, content)

    def read_text(self, filename: str) -> str:
        """Read text through the file service."""

        return self.file_service.read_text(filename)

    # --------------------------------------------------
    # Conversation management
    # --------------------------------------------------

    def get_conversation_history(self) -> list[dict[str, str]]:
        """Load the current conversation from SQLite."""

        return self.conversation_repository.get_messages(
            self.conversation_id
        )

    # --------------------------------------------------
    # Personal memory management
    # --------------------------------------------------

    def save_memory(
        self,
        memory_key: str,
        memory_value: str,
        category: str = "general",
    ) -> None:
        """Save a personal memory."""

        self.memory_service.save_memory(
            memory_key,
            memory_value,
            category,
        )

    def get_memory(self, memory_key: str) -> dict | None:
        """Retrieve a specific personal memory."""

        return self.memory_service.get_memory(memory_key)

    def get_all_memories(self) -> list[dict]:
        """Retrieve all stored personal memories."""

        return self.memory_service.get_all_memories()

    def search_memories(self, search_text: str) -> list[dict]:
        """Search stored personal memories."""

        return self.memory_service.search_memories(search_text)

    def delete_memory(self, memory_key: str) -> bool:
        """Delete a personal memory."""

        return self.memory_service.delete_memory(memory_key)

    # --------------------------------------------------
    # Automatic memory extraction
    # --------------------------------------------------

    @staticmethod
    def extract_memory_request(
        message: str,
    ) -> tuple[str, str, str] | None:
        """Extract information from an explicit memory instruction."""

        command_pattern = (
            r"^\s*(?:please\s+)?"
            r"(?:remember|save|store)\s+"
            r"(?:that\s+)?(.+?)\s*[.!?]*$"
        )

        match = re.match(
            command_pattern,
            message,
            re.IGNORECASE,
        )

        if not match:
            return None

        fact = match.group(1).strip()

        parts = re.split(
            r"\s+(?:is|are|=)\s+",
            fact,
            maxsplit=1,
            flags=re.IGNORECASE,
        )

        if len(parts) != 2:
            return None

        key = parts[0].strip()
        value = parts[1].strip()

        # Remove common introductory words.
        key = re.sub(
            r"^(?:my|our|the)\s+",
            "",
            key,
            flags=re.IGNORECASE,
        )

        # Convert the memory key into a database-friendly format.
        key = re.sub(
            r"[^a-zA-Z0-9]+",
            "_",
            key,
        ).strip("_").lower()

        value = value.strip(" .!?")

        if not key or not value:
            return None

        # Determine the memory category.
        if any(
            word in key
            for word in ["favorite", "favourite", "preferred"]
        ):
            category = "preference"

        elif "project" in key:
            category = "project"

        elif any(
            word in key
            for word in ["job", "company", "role"]
        ):
            category = "work"

        else:
            category = "general"

        return key, value, category

    # --------------------------------------------------
    # Main message processing
    # --------------------------------------------------

    def handle_message(
        self,
        messages: list[dict[str, str]],
    ) -> str:
        """Process a user message and persist the conversation."""

        if not messages:
            raise ValueError(
                "Conversation messages cannot be empty."
            )

        latest_message = messages[-1]

        if latest_message["role"] != "user":
            raise ValueError(
                "The latest message must be from the user."
            )

        user_content = latest_message["content"]

        # Save the user's message.
        self.conversation_repository.add_message(
            self.conversation_id,
            "user",
            user_content,
        )

        # Check for an explicit memory-saving instruction.
        memory_data = self.extract_memory_request(
            user_content
        )

        if memory_data:

            memory_key, memory_value, category = memory_data

            # Save the extracted information to SQLite.
            self.memory_service.save_memory(
                memory_key,
                memory_value,
                category,
            )

            response = (
                "I've saved that to your personal memory. "
                f"I'll remember that "
                f"{memory_key.replace('_', ' ')} "
                f"is {memory_value}."
            )

        else:

            # Retrieve saved personal memories.
            memories = self.memory_service.get_all_memories()

            # Generate the chatbot response using conversation
            # history and saved personal memories.
            response = self.chatbot_service.get_response(
                messages,
                memories=memories,
            )

        # Save the assistant's response.
        self.conversation_repository.add_message(
            self.conversation_id,
            "assistant",
            response,
        )

        return response