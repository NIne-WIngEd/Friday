from __future__ import annotations

from pathlib import Path
from typing import Any

from ollama import Client, ResponseError

from actions import ComputerAction, action_json_schema, parse_action
from prompt import build_prompt


class ModelError(Exception):
    """Base error for local model failures."""


class ModelConnectionError(ModelError):
    """Raised when the Ollama server cannot be reached."""


class ModelResponseError(ModelError):
    """Raised when the model returns an invalid response."""


class LocalModel:
    """Connects the computer-use agent to a local Ollama model."""

    def __init__(
        self,
        model_name: str = "qwen2.5vl:7b",
        host: str = "http://localhost:11434",
        temperature: float = 0.0,
    ) -> None:
        self.model_name = model_name
        self.temperature = temperature
        self.client = Client(host=host)

    def generate_action(
        self,
        task: str,
        screenshot_path: str | Path,
        screen_width: int,
        screen_height: int,
        action_history: list[dict[str, Any]] | None = None,
    ) -> ComputerAction:
        """Generate and validate the next computer action."""

        screenshot = Path(screenshot_path)

        if not screenshot.exists():
            raise ModelError(
                f"Screenshot does not exist: {screenshot}"
            )

        if not screenshot.is_file():
            raise ModelError(
                f"Screenshot path is not a file: {screenshot}"
            )

        prompt = build_prompt(
            task=task,
            screen_width=screen_width,
            screen_height=screen_height,
            action_history=action_history,
        )

        try:
            response = self.client.chat(
                model=self.model_name,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                        "images": [screenshot],
                    }
                ],
                format=action_json_schema(),
                options={
                    "temperature": self.temperature,
                },
                stream=False,
            )

        except ResponseError as error:
            raise ModelResponseError(
                f"Ollama rejected the request: {error}"
            ) from error

        except ConnectionError as error:
            raise ModelConnectionError(
                "Could not connect to Ollama. Make sure Ollama is running."
            ) from error

        except Exception as error:
            raise ModelError(
                f"Unexpected local model error: {error}"
            ) from error

        content = response.message.content

        if not content or not content.strip():
            raise ModelResponseError(
                "The local model returned an empty response."
            )

        try:
            return parse_action(content)

        except Exception as error:
            raise ModelResponseError(
                f"The local model returned an invalid action: {content}"
            ) from error