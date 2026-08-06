"""
main.py

Friday's main loop.
"""

from computer import Computer
from model import Model
from prompt import SYSTEM_PROMPT


def main():
    computer = Computer()
    model = Model()

    goal = input("Open word and write me a paragraph on How AI is good.\n> ")

    while True:
        # Take the latest screenshot
        screenshot = computer.take_screenshot()

        # Build the user prompt
        user_prompt = f"""
Current Goal:
{goal}

This is the latest screenshot of the computer.

Figure out the next step.

If the task is complete, simply output:

TASK_COMPLETE

Otherwise, output ONLY executable Python code.
"""

        # Ask Gemini what to do next
        response = model.send(
            SYSTEM_PROMPT,
            user_prompt,
            screenshot,
        )

        # Stop if the task is finished
        if response.strip() == "TASK_COMPLETE":
            print("Task completed.")
            break

        # Execute the generated Python
        result = computer.execute(response)

        # Optional: print any errors for debugging
        if result["stderr"]:
            print(result["stderr"])


if __name__ == "__main__":
    main()