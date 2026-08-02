"""
model.py

Maintains a continuous conversation with Gemini.

Its only job is to:
1. Send the goal and latest screenshot to Gemini.
2. Keep the conversation alive.
3. Return the Python code Gemini generates.
"""

import os

from google import genai


class Model:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("GEMINI_API_KEY not found.")

        self.client = genai.Client(api_key=api_key)
        self.model = "gemini-2.5-flash"

        # Stores the conversation history so Gemini remembers
        # the goal and previous screenshots.
        self.history = []

    def send(
        self,
        system_prompt: str,
        user_prompt: str,
        screenshot,
    ) -> str:
        """
        Sends the latest computer state to Gemini and returns
        the Python code it generates.
        """

        self.history.append(
            {
                "role": "user",
                "parts": [
                    {"text": f"{system_prompt}\n\n{user_prompt}"},
                    screenshot,
                ],
            }
        )

        response = self.client.models.generate_content(
            model=self.model,
            contents=self.history,
        )

        self.history.append(
            {
                "role": "model",
                "parts": [
                    {"text": response.text},
                ],
            }
        )

        return response.text