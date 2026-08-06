from __future__ import annotations

from pathlib import Path
from typing import Any

from actions import FailAction, FinishAction
from computer import Computer, ComputerError
from model import LocalModel, ModelError


class AgentError(Exception):
    """Base error for agent failures."""


class StepLimitError(AgentError):
    """Raised when the agent reaches its maximum step count."""


class ComputerAgent:
    """Coordinates the model and computer-control loop."""

    def __init__(
        self,
        model: LocalModel | None = None,
        computer: Computer | None = None,
        max_steps: int = 50,
    ) -> None:
        if max_steps < 1:
            raise ValueError("max_steps must be at least 1.")

        self.model = model or LocalModel()
        self.computer = computer or Computer()
        self.max_steps = max_steps

    def run(self, task: str) -> str:
        """Run the agent until the task succeeds, fails, or times out."""

        cleaned_task = task.strip()

        if not cleaned_task:
            raise ValueError("Task cannot be empty.")

        action_history: list[dict[str, Any]] = []

        for step_number in range(1, self.max_steps + 1):
            screenshot_path = self._capture_step_screenshot(step_number)
            screen_width, screen_height = self.computer.screen_size()

            try:
                action = self.model.generate_action(
                    task=cleaned_task,
                    screenshot_path=screenshot_path,
                    screen_width=screen_width,
                    screen_height=screen_height,
                    action_history=action_history,
                )
            except ModelError as error:
                raise AgentError(
                    f"Model failed during step {step_number}: {error}"
                ) from error

            action_record = action.model_dump(mode="json")
            action_record["step"] = step_number
            action_history.append(action_record)

            print(
                f"[Step {step_number}] "
                f"{action.action.value}: {action.reason}"
            )

            if isinstance(action, FinishAction):
                return action.summary

            if isinstance(action, FailAction):
                raise AgentError(action.error)

            try:
                self.computer.execute(action)
            except ComputerError as error:
                raise AgentError(
                    f"Computer action failed during step {step_number}: {error}"
                ) from error

            except Exception as error:
                raise AgentError(
                    f"Unexpected execution error during step {step_number}: "
                    f"{error}"
                ) from error

        raise StepLimitError(
            f"The task did not finish within {self.max_steps} steps."
        )

    def _capture_step_screenshot(self, step_number: int) -> Path:
        """Capture the screen before requesting the next action."""

        filename = f"step_{step_number:03d}.png"

        try:
            _, screenshot_path = self.computer.take_screenshot(
                filename=filename
            )
        except Exception as error:
            raise AgentError(
                f"Could not capture screenshot for step {step_number}: {error}"
            ) from error

        return screenshot_path
