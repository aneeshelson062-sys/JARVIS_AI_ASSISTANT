class MemoryRepository:
    """Handles personal memory database operations."""

    def __init__(self, database):
        self.database = database

    def save_memory(
        self,
        memory_key: str,
        memory_value: str,
        category: str = "general",
    ) -> None:
        """Save a new memory or update an existing one."""

        if not memory_key.strip() or not memory_value.strip():
            raise ValueError("Memory key and value cannot be empty.")

        with self.database.get_connection() as connection:
            connection.execute(
                """
                INSERT INTO memories (
                    memory_key,
                    memory_value,
                    category
                )
                VALUES (?, ?, ?)

                ON CONFLICT(memory_key)
                DO UPDATE SET
                    memory_value = excluded.memory_value,
                    category = excluded.category,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (memory_key, memory_value, category),
            )

    def get_memory(self, memory_key: str) -> dict | None:
        """Retrieve a memory using its key."""

        with self.database.get_connection() as connection:
            row = connection.execute(
                """
                SELECT memory_key, memory_value, category,
                       created_at, updated_at
                FROM memories
                WHERE memory_key = ?
                """,
                (memory_key,),
            ).fetchone()

        if row is None:
            return None

        return {
            "memory_key": row[0],
            "memory_value": row[1],
            "category": row[2],
            "created_at": row[3],
            "updated_at": row[4],
        }

    def get_all_memories(self) -> list[dict]:
        """Retrieve all stored personal memories."""

        with self.database.get_connection() as connection:
            rows = connection.execute(
                """
                SELECT memory_key, memory_value, category,
                       created_at, updated_at
                FROM memories
                ORDER BY updated_at DESC
                """
            ).fetchall()

        return [
            {
                "memory_key": row[0],
                "memory_value": row[1],
                "category": row[2],
                "created_at": row[3],
                "updated_at": row[4],
            }
            for row in rows
        ]

    def search_memories(self, search_text: str) -> list[dict]:
        """Search personal memories by key or value."""

        if not search_text.strip():
            return []

        search_pattern = f"%{search_text}%"

        with self.database.get_connection() as connection:
            rows = connection.execute(
                """
                SELECT memory_key, memory_value, category,
                       created_at, updated_at
                FROM memories
                WHERE memory_key LIKE ? COLLATE NOCASE
                   OR memory_value LIKE ? COLLATE NOCASE
                ORDER BY updated_at DESC
                """,
                (search_pattern, search_pattern),
            ).fetchall()

        return [
            {
                "memory_key": row[0],
                "memory_value": row[1],
                "category": row[2],
                "created_at": row[3],
                "updated_at": row[4],
            }
            for row in rows
        ]

    def delete_memory(self, memory_key: str) -> bool:
        """Delete a memory using its key."""

        with self.database.get_connection() as connection:
            cursor = connection.execute(
                """
                DELETE FROM memories
                WHERE memory_key = ?
                """,
                (memory_key,),
            )

            return cursor.rowcount > 0