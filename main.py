"""
main.py - CLI interface for the tool-calling agent.

Usage:
    python main.py

Type 'quit' to exit.
"""

import io
import sys
from dotenv import load_dotenv

# Force UTF-8 output to avoid encoding errors on Windows CP1252 consoles
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

# Load ANTHROPIC_API_KEY from .env before importing the agent
load_dotenv()

from agent import ToolCallingAgent


def main():
    # Create the agent instance
    agent = ToolCallingAgent()

    print("=" * 55)
    print("  Tool-Calling Agent (powered by Claude)")
    print("  Tools: get_weather | calculate | get_time")
    print("  Type 'quit' to exit.")
    print("=" * 55)
    print()

    # Main input loop
    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        # Exit condition
        if user_input.lower() == "quit":
            print("Goodbye!")
            break

        # Skip empty input
        if not user_input:
            continue

        # Pass to agent and print response
        response = agent.run(user_input)
        print(f"\nAssistant: {response}\n")


if __name__ == "__main__":
    main()
