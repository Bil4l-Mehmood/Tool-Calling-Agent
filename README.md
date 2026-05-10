# Tool-Calling Agent

A Python CLI chatbot powered by Claude claude-opus-4-5 (Anthropic) that demonstrates the tool-calling (function-calling) pattern, where an AI model decides when to invoke real functions to answer user questions.

---

## What the Project Does

The agent accepts natural-language questions in the terminal and calls three built-in tools to produce accurate answers:

| Tool | What it does |
|---|---|
| get_weather(city) | Returns simulated weather data for a city |
| calculate(expression) | Safely evaluates a math expression |
| get_time(timezone) | Returns the current date and time for a timezone |

Claude reads the user message, decides which tool(s) to call, gets the results, and writes a natural-language reply automatically.

---

## How Tool Calling Works

```
User message
     |
     v
Claude (claude-opus-4-5)
  - Reads the message
  - Decides which tool to call, e.g. get_weather('Karachi')
     |
     v
agent.py dispatches the call to tools.py
     |
     v
Tool result is sent back to Claude
     |
     v
Claude writes a final natural-language response
     |
     v
Response is printed to the terminal
```

Each tool returns a structured JSON response like this:

```
{
  "success": true,
  "result": { ... },
  "error": null
}
```

The agentic loop in agent.py repeats until Claude's stop_reason is end_turn, meaning it has enough information to reply without calling more tools.

---

## Project Structure

```
tool_calling_agent/
├── main.py           <- CLI entry point (run this)
├── agent.py          <- ToolCallingAgent class and agentic loop
├── tools.py          <- get_weather, calculate, get_time
├── requirements.txt  <- Python dependencies
├── .env              <- Your API key (do NOT commit to git)
└── .env.example      <- Template for .env
```

---

## Setup and Installation

### 1. Go to the project folder

```
cd tool_calling_agent
```

### 2. Install dependencies

```
pip install -r requirements.txt
```

### 3. Add your Anthropic API key

Copy the example file and fill in your key:

Windows:
```
copy .env.example .env
```

macOS / Linux:
```
cp .env.example .env
```

Open .env and set:
```
ANTHROPIC_API_KEY=your_real_key_here
```

Get a key at: https://console.anthropic.com

---

## How to Run

```
python main.py
```

Type any question and press Enter. Type quit to exit.

---

## Example Inputs and Outputs

### 1. Weather query

Input:
```
You: What's the weather in Karachi?
```

Output:
```
[Tool Call] get_weather({'city': 'Karachi'})
[Tool Result] {"success": true, "result": {"city": "Karachi", "temperature_c": 35, "temperature_f": 95.0, "condition": "Sunny", ...}}
