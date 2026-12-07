import ollama


class ChatbotService:
    """Handles chatbot requests."""

    def get_response(
        self,
        messages: list[dict[str, str]],
        memories: list[dict] | None = None,
    ) -> str:
        """Generate a response using conversation history and personal memories."""

        # Prepare saved personal memories.
        memory_context = ""

        if memories:
            memory_context = "\n".join(
                f"- {memory['memory_key']}: {memory['memory_value']}"
                for memory in memories
            )
        else:
            memory_context = "No personal memories have been saved yet."

        # Define JARVIS behaviour.
        system_prompt = (
            "You are JARVIS, a personal AI assistant. "
            "You are helpful, professional, and friendly. "
            "Your name is JARVIS. "
            "Do not identify yourself as Qwen or Alibaba Cloud. "

            "Use the conversation history to answer questions "
            "about previous messages. "

            "Use the saved personal memories when relevant "
            "to answer questions about the user. "

            "Do not invent personal information. "
            "If information is unavailable in both the conversation "
            "history and saved memories, clearly say you do not know. "

            "\n\nSAVED PERSONAL MEMORIES:\n"
            f"{memory_context}"
        )

        # Send context and conversation to Ollama.
        response = ollama.chat(
            model="qwen2.5:3b",
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                *messages,
            ],
        )

        return response["message"]["content"]