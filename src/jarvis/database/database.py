import sqlite3

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path


class Database:
    """Manages the JARVIS SQLite database."""

    def __init__(self, database_path: Path) -> None:
        """Initialize the database manager."""

        self.database_path = database_path

        # Create the parent directory if it doesn't exist.
        self.database_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        # Create database tables.
        self.initialize_database()

    @contextmanager
    def get_connection(self) -> Iterator[sqlite3.Connection]:
        """Create and safely manage a database connection."""

        connection = sqlite3.connect(
            self.database_path,
            timeout=30,
        )

        # Enable foreign-key constraints.
        connection.execute("PRAGMA foreign_keys = ON")

        try:
            yield connection

            # Save changes if everything succeeds.
            connection.commit()

        except Exception:
            # Undo changes if an error occurs.
            connection.rollback()
            raise

        finally:
            # Always close the database connection.
            connection.close()

    def initialize_database(self) -> None:
        """Create the required database tables."""

        with self.get_connection() as connection:

            # Conversations table
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS conversations (
                    id TEXT PRIMARY KEY,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

            # Messages table
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                    FOREIGN KEY (conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE
                )
                """
            )

            # Index for faster conversation message retrieval.
            connection.execute(
                """
                CREATE INDEX IF NOT EXISTS
                idx_messages_conversation_id
                ON messages(conversation_id)
                """
            )

            # Personal memories table.
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    memory_key TEXT NOT NULL UNIQUE,
                    memory_value TEXT NOT NULL,
                    category TEXT NOT NULL DEFAULT 'general',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )