"""Quick test of three example queries without interactive input."""
from dotenv import load_dotenv
load_dotenv()
from agent import ToolCallingAgent

agent = ToolCallingAgent()

queries = [
    "What's the weather in Karachi?",
    "Calculate 15 * 23 + 100",
    "What time is it in UTC?",
]

for q in queries:
    print("=" * 50)
    print(f"YOU: {q}")
    print("-" * 50)
    answer = agent.run(q)
    print(f"ASSISTANT: {answer}")
    print()
