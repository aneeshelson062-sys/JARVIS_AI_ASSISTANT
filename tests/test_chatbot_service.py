import unittest

from jarvis.chatbot import ChatbotService


class TestChatbotService(unittest.TestCase):
    def test_get_response_returns_message(self):
        chatbot = ChatbotService()

        response = chatbot.get_response("Hello JARVIS")

        self.assertEqual(response, "JARVIS received: Hello JARVIS")


if __name__ == "__main__":
    unittest.main()