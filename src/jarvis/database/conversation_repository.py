from uuid import uuid4

from jarvis.database.database import Database


class ConversationRepository:
    """Handles conversation and message database operations."""

    def __init__(self, database: Database) -> None:
        self.database = database

    def create_conversation(self) -> str:
        """Create a new conversation and return its ID."""

        conversation_id = str(uuid4())

        with self.database.get_connection() as connection:
            connection.execute(
                """
                INSERT INTO conversations (id)
                VALUES (?)
                """,
                (conversation_id,),
            )

        return conversation_id

    def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
    ) -> None:
        """Save a message inside an existing conversation."""

        if role not in ("user", "assistant", "system"):
            raise ValueError(f"Invalid message role: {role}")

        if not content.strip():
            raise ValueError("Message content cannot be empty.")

        with self.database.get_connection() as connection:

            connection.execute(
                """
                INSERT INTO messages (
                    conversation_id,
                    role,
                    content
                )
                VALUES (?, ?, ?)
                """,
                (conversation_id, role, content),
            )

            connection.execute(
                """
                UPDATE conversations
                SET updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (conversation_id,),
            )

    def get_messages(
        self,
        conversation_id: str,
    ) -> list[dict[str, str]]:
        """Retrieve all messages from a conversation."""

        with self.database.get_connection() as connection:

            rows = connection.execute(
                """
                SELECT role, content
                FROM messages
                WHERE conversation_id = ?
                ORDER BY id ASC
                """,
                (conversation_id,),
            ).fetchall()

        return [
            {
                "role": row[0],
                "content": row[1],
            }
            for row in rows
        ]

    def search_messages(
        self,
        search_text: str,
    ) -> list[dict[str, str]]:
        """Search historical messages using text matching."""

        if not search_text.strip():
         raise ValueError("Search text cannot be empty.")

        with self.database.get_connection() as connection:

            rows = connection.execute(
                """
                SELECT
                    conversation_id,
                    role,
                    content,
                    created_at
                FROM messages
                WHERE content LIKE ? COLLATE NOCASE
                ORDER BY id DESC
                """,
                (f"%{search_text}%",),
            ).fetchall()

        return [
            {
                "conversation_id": row[0],
                "role": row[1],
                "content": row[2],
                "created_at": row[3],
            }
            for row in rows
        ]

    def get_latest_conversation_id(self) -> str | None:
         """Return the most recently created conversation ID."""

         with self.database.get_connection() as connection:
          row = connection.execute(
            """
            SELECT id
            FROM conversations
            ORDER BY created_at DESC, rowid DESC
            LIMIT 1
            """
        ).fetchone()

         if row is None:
          return None
 
         return row[0]