"""
agent.py - Claude-powered tool-calling agent using the Anthropic Python SDK.
"""

import json
import anthropic
from tools import get_weather, calculate, get_time


class ToolCallingAgent:
    def __init__(self):
        # Initialize the Anthropic client (reads ANTHROPIC_API_KEY from environment)
        self.client = anthropic.Anthropic()
        self.model = "claude-opus-4-5"

        # Tool definitions in Anthropic format
        self.tools = [
            {
                "name": "get_weather",
                "description": "Get weather for a city",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "city": {"type": "string", "description": "City name"}
                    },
                    "required": ["city"]
                }
            },
            {
                "name": "calculate",
                "description": "Calculate a math expression",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "expression": {"type": "string", "description": "Math expression to evaluate"}
                    },
                    "required": ["expression"]
                }
            },
            {
                "name": "get_time",
                "description": "Get current time for a timezone",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "timezone": {"type": "string", "description": "Timezone like UTC, Asia/Karachi"}
                    },
                    "required": ["timezone"]
                }
            }
        ]

        # Map tool names to actual functions from tools.py
        self.tool_functions = {
            "get_weather": get_weather,
            "calculate":   calculate,
            "get_time":    get_time,
        }

    def run(self, user_message: str) -> str:
        """
        Send a user message to Claude, handle any tool calls, and return
        the final text response.

        Args:
            user_message: The user's input string.

        Returns:
            Claude's final text response as a string.
        """
        try:
            messages = [{"role": "user", "content": user_message}]

            # ── First API call ──────────────────────────────────────────
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                tools=self.tools,
                messages=messages,
            )

            # ── Agentic loop: keep going while Claude requests tools ────
            while response.stop_reason == "tool_use":

                # Collect all tool_use blocks from this response
                tool_use_blocks = [
                    block for block in response.content
                    if block.type == "tool_use"
                ]

                # Append the assistant's response to the conversation
                messages.append({"role": "assistant", "content": response.content})

                # Execute each tool and build the tool_result list
                tool_results = []
                for tool_use in tool_use_blocks:
                    tool_name  = tool_use.name
                    tool_input = tool_use.input

                    print(f"[Tool Call] {tool_name}({tool_input})")

                    # Dispatch to the correct function
                    func = self.tool_functions.get(tool_name)
                    if func is None:
                        result = {"success": False, "result": None,
                                  "error": f"Unknown tool: '{tool_name}'"}
                    else:
                        result = func(**tool_input)

                    print(f"[Tool Result] {json.dumps(result, indent=2)}")

                    tool_results.append({
                        "type":        "tool_result",
                        "tool_use_id": tool_use.id,
                        "content":     json.dumps(result),
                    })

                # Feed tool results back to Claude
                messages.append({"role": "user", "content": tool_results})

                # ── Next API call ───────────────────────────────────────
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=4096,
                    tools=self.tools,
                    messages=messages,
                )

            # ── Extract final text response ─────────────────────────────
            return self._extract_text(response)

        except anthropic.APIConnectionError as e:
            return f"[Error] Could not connect to Anthropic API: {e}"
        except anthropic.AuthenticationError:
            return "[Error] Invalid ANTHROPIC_API_KEY. Check your .env file."
        except anthropic.RateLimitError:
            return "[Error] Rate limit exceeded. Please wait and try again."
        except anthropic.APIError as e:
            return f"[Error] Anthropic API error: {e}"
        except Exception as e:
            return f"[Error] Unexpected error: {e}"

    @staticmethod
    def _extract_text(response) -> str:
        """
        Join all text blocks from a Claude response into a single string.
        Non-ASCII characters (e.g. emoji) are replaced with '?' so the
        output prints safely on Windows CP1252 consoles.
        """
        parts = [
            block.text
            for block in response.content
            if hasattr(block, "text")
        ]
        text = " ".join(parts).strip()
        # Replace any character that can't be encoded in ASCII (emoji, etc.)
        return text.encode("ascii", errors="replace").decode("ascii")
