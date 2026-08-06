from __future__ import annotations

import time
from datetime import datetime
from pathlib import Path

import pyautogui
from PIL import Image

from actions import (
    ClickAction,
    ComputerAction,
    DoubleClickAction,
    FailAction,
    FinishAction,
    HotkeyAction,
    MoveAction,
    PressAction,
    RightClickAction,
    ScrollAction,
    TypeAction,
    WaitAction,
)


class ComputerError(Exception):
    """Base error for computer-control failures."""


class InvalidCoordinateError(ComputerError):
    """Raised when a coordinate is outside the screen."""


class Computer:
    """Controls the mouse, keyboard, and screen."""

    def __init__(
        self,
        screenshot_dir: str | Path = "screenshots",
        action_pause: float = 0.2,
    ) -> None:
        self.screenshot_dir = Path(screenshot_dir)
        self.screenshot_dir.mkdir(parents=True, exist_ok=True)

        self.action_pause = action_pause

        # Moving the mouse to a screen corner stops PyAutoGUI.
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = action_pause

    def screen_size(self) -> tuple[int, int]:
        """Return the current screen width and height."""

        size = pyautogui.size()
        return size.width, size.height

    def mouse_position(self) -> tuple[int, int]:
        """Return the current mouse position."""

        position = pyautogui.position()
        return position.x, position.y

    def validate_coordinates(self, x: int, y: int) -> None:
        """Confirm that a coordinate is inside the current screen."""

        width, height = self.screen_size()

        if not 0 <= x < width:
            raise InvalidCoordinateError(
                f"x coordinate {x} is outside the screen width {width}."
            )

        if not 0 <= y < height:
            raise InvalidCoordinateError(
                f"y coordinate {y} is outside the screen height {height}."
            )

    def take_screenshot(
        self,
        filename: str | None = None,
    ) -> tuple[Image.Image, Path]:
        """Capture the screen and save it to the screenshot directory."""

        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            filename = f"screenshot_{timestamp}.png"

        path = self.screenshot_dir / filename
        image = pyautogui.screenshot()
        image.save(path)

        return image, path

    def move_mouse(
        self,
        x: int,
        y: int,
        duration: float = 0.2,
    ) -> None:
        """Move the cursor to a screen coordinate."""

        self.validate_coordinates(x, y)
        pyautogui.moveTo(x, y, duration=duration)

    def click(self, x: int, y: int) -> None:
        """Perform a left click."""

        self.validate_coordinates(x, y)
        pyautogui.click(x=x, y=y, button="left")

    def double_click(self, x: int, y: int) -> None:
        """Perform a left double click."""

        self.validate_coordinates(x, y)
        pyautogui.doubleClick(
            x=x,
            y=y,
            interval=0.1,
            button="left",
        )

    def right_click(self, x: int, y: int) -> None:
        """Perform a right click."""

        self.validate_coordinates(x, y)
        pyautogui.click(x=x, y=y, button="right")

    def type_text(
        self,
        text: str,
        interval: float = 0.01,
    ) -> None:
        """Type text into the currently focused application."""

        pyautogui.write(text, interval=interval)

    def press_key(
        self,
        key: str,
        presses: int = 1,
        interval: float = 0.05,
    ) -> None:
        """Press one keyboard key one or more times."""

        normalized_key = key.strip().lower()

        if normalized_key not in pyautogui.KEYBOARD_KEYS:
            raise ComputerError(f"Unsupported keyboard key: {key}")

        pyautogui.press(
            normalized_key,
            presses=presses,
            interval=interval,
        )

    def press_hotkey(self, keys: list[str]) -> None:
        """Press a keyboard shortcut."""

        normalized_keys = [key.strip().lower() for key in keys]

        invalid_keys = [
            key
            for key in normalized_keys
            if key not in pyautogui.KEYBOARD_KEYS
        ]

        if invalid_keys:
            raise ComputerError(
                f"Unsupported hotkey keys: {', '.join(invalid_keys)}"
            )

        pyautogui.hotkey(*normalized_keys)

    def scroll(
        self,
        amount: int,
        x: int | None = None,
        y: int | None = None,
    ) -> None:
        """Scroll at the current or requested mouse position."""

        if (x is None) != (y is None):
            raise ComputerError(
                "Scroll coordinates must include both x and y."
            )

        if x is not None and y is not None:
            self.validate_coordinates(x, y)
            pyautogui.moveTo(x, y, duration=0.2)

        pyautogui.scroll(amount)

    def wait(self, seconds: float) -> None:
        """Pause while the interface updates."""

        time.sleep(seconds)

    def execute(self, action: ComputerAction) -> str | None:
        """Execute one validated computer action."""

        if isinstance(action, ClickAction):
            self.click(action.x, action.y)

        elif isinstance(action, DoubleClickAction):
            self.double_click(action.x, action.y)

        elif isinstance(action, RightClickAction):
            self.right_click(action.x, action.y)

        elif isinstance(action, MoveAction):
            self.move_mouse(
                action.x,
                action.y,
                duration=action.duration,
            )

        elif isinstance(action, TypeAction):
            self.type_text(
                action.text,
                interval=action.interval,
            )

        elif isinstance(action, PressAction):
            self.press_key(
                action.key,
                presses=action.presses,
                interval=action.interval,
            )

        elif isinstance(action, HotkeyAction):
            self.press_hotkey(action.keys)

        elif isinstance(action, ScrollAction):
            self.scroll(
                action.amount,
                x=action.x,
                y=action.y,
            )

        elif isinstance(action, WaitAction):
            self.wait(action.seconds)

        elif isinstance(action, FinishAction):
            return action.summary

        elif isinstance(action, FailAction):
            raise ComputerError(action.error)

        else:
            raise ComputerError(
                f"Unsupported action object: {type(action).__name__}"
            )

        return None