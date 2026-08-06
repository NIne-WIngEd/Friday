from __future__ import annotations

import sys

from agent import AgentError, ComputerAgent, StepLimitError


def main() -> int:
    """Start the computer-use agent."""

    task = " ".join(sys.argv[1:]).strip()

    if not task:
        task = input("What should Friday do? ").strip()

    if not task:
        print("A task is required.")
        return 1

    agent = ComputerAgent()

    try:
        result = agent.run(task)

    except StepLimitError as error:
        print(f"Agent stopped: {error}")
        return 2

    except AgentError as error:
        print(f"Agent failed: {error}")
        return 1

    except KeyboardInterrupt:
        print("\nAgent stopped by user.")
        return 130

    print(f"Task completed: {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())