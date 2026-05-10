"""
tools.py - Collection of tools for the tool-calling agent.

Each tool returns a structured JSON-compatible dict:
  {"success": True/False, "result": ..., "error": "...if any"}
"""

import json
import math
import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

try:
    import tzdata  # noqa: F401  # makes IANA timezone DB available on Windows
except ImportError:
    pass  # tzdata not installed; zoneinfo will use the OS DB (Linux/macOS)


# ---------------------------------------------------------------------------
# Tool 1: get_weather
# ---------------------------------------------------------------------------

def get_weather(city: str) -> dict:
    """
    Return fake (simulated) weather data for the given city.

    Args:
        city: Name of the city to fetch weather for.

    Returns:
        dict with keys: success, result (weather info dict), error
    """
    try:
        if not city or not isinstance(city, str):
            raise ValueError("City must be a non-empty string.")

        city = city.strip()

        # Simulated weather database
        FAKE_WEATHER: dict[str, dict] = {
            "new york":    {"temperature_c": 18, "condition": "Partly Cloudy", "humidity_pct": 65, "wind_kph": 14},
            "london":      {"temperature_c": 12, "condition": "Overcast",      "humidity_pct": 80, "wind_kph": 20},
            "tokyo":       {"temperature_c": 24, "condition": "Sunny",         "humidity_pct": 55, "wind_kph": 8},
            "paris":       {"temperature_c": 15, "condition": "Light Rain",    "humidity_pct": 75, "wind_kph": 18},
            "sydney":      {"temperature_c": 22, "condition": "Clear",         "humidity_pct": 60, "wind_kph": 12},
            "dubai":       {"temperature_c": 38, "condition": "Hot & Sunny",   "humidity_pct": 30, "wind_kph": 10},
            "karachi":     {"temperature_c": 35, "condition": "Sunny",         "humidity_pct": 45, "wind_kph": 15},
            "lahore":      {"temperature_c": 32, "condition": "Hazy",          "humidity_pct": 50, "wind_kph": 9},
            "islamabad":   {"temperature_c": 28, "condition": "Partly Cloudy", "humidity_pct": 58, "wind_kph": 11},
        }

        key = city.lower()
        if key in FAKE_WEATHER:
            data = FAKE_WEATHER[key]
        else:
            # Generic default for unknown cities
            data = {
                "temperature_c": 20,
                "condition":     "Unknown / Data Unavailable",
                "humidity_pct":  50,
                "wind_kph":      0,
            }

        result = {
            "city":          city.title(),
            "temperature_c": data["temperature_c"],
            "temperature_f": round(data["temperature_c"] * 9 / 5 + 32, 1),
            "condition":     data["condition"],
            "humidity_pct":  data["humidity_pct"],
            "wind_kph":      data["wind_kph"],
            "source":        "Simulated / Fake Data",
        }

        return {"success": True, "result": result, "error": None}

    except Exception as exc:
        return {"success": False, "result": None, "error": str(exc)}


# ---------------------------------------------------------------------------
# Tool 2: calculate
# ---------------------------------------------------------------------------

# Safe namespace for eval – only expose pure math names, no builtins.
_SAFE_MATH_GLOBALS = {
    "__builtins__": {},          # block all built-in functions
    **{name: getattr(math, name) for name in dir(math) if not name.startswith("_")},
    # Handy aliases
    "abs": abs,
    "round": round,
    "min": min,
    "max": max,
    "pow": pow,
}


def calculate(expression: str) -> dict:
    """
    Safely evaluate a mathematical expression string.

    Allowed: arithmetic operators, math module functions (sin, cos, sqrt, …),
             abs, round, min, max, pow.
    Blocked: any access to builtins, imports, attribute access, etc.

    Args:
        expression: A math expression string, e.g. "2 ** 10 + sqrt(144)".

    Returns:
        dict with keys: success, result (numeric value), error
    """
    try:
        if not expression or not isinstance(expression, str):
            raise ValueError("Expression must be a non-empty string.")

        expression = expression.strip()

        # Reject obviously dangerous patterns before eval
        forbidden = ["import", "__", "open", "exec", "eval", "compile",
                     "getattr", "setattr", "delattr", "globals", "locals"]
        for token in forbidden:
            if token in expression:
                raise ValueError(f"Forbidden token in expression: '{token}'")

        result = eval(expression, _SAFE_MATH_GLOBALS, {})  # noqa: S307

        # Ensure the result is a plain number
        if not isinstance(result, (int, float, complex)):
            raise TypeError(f"Expression did not evaluate to a number (got {type(result).__name__}).")

        # Convert complex with zero imaginary part to float for cleaner output
        if isinstance(result, complex) and result.imag == 0:
            result = result.real

        return {"success": True, "result": result, "error": None}

    except ZeroDivisionError:
        return {"success": False, "result": None, "error": "Division by zero."}
    except (SyntaxError, NameError, TypeError, ValueError) as exc:
        return {"success": False, "result": None, "error": str(exc)}
    except Exception as exc:
        return {"success": False, "result": None, "error": f"Unexpected error: {exc}"}


# ---------------------------------------------------------------------------
# Tool 3: get_time
# ---------------------------------------------------------------------------

def get_time(timezone: str) -> dict:
    """
    Return the current date and time for the specified IANA timezone.

    Args:
        timezone: IANA timezone string, e.g. "America/New_York", "Asia/Karachi", "UTC".

    Returns:
        dict with keys: success, result (time info dict), error
    """
    try:
        if not timezone or not isinstance(timezone, str):
            raise ValueError("Timezone must be a non-empty string.")

        timezone = timezone.strip()

        tz = ZoneInfo(timezone)  # raises ZoneInfoNotFoundError for invalid names
        now = datetime.datetime.now(tz)

        result = {
            "timezone":      timezone,
            "datetime_iso":  now.isoformat(),
            "date":          now.strftime("%Y-%m-%d"),
            "time":          now.strftime("%H:%M:%S"),
            "time_12h":      now.strftime("%I:%M:%S %p"),
            "day_of_week":   now.strftime("%A"),
            "utc_offset":    now.strftime("%z"),
        }

        return {"success": True, "result": result, "error": None}

    except ZoneInfoNotFoundError:
        return {
            "success": False,
            "result":  None,
            "error":   (
                f"Unknown timezone '{timezone}'. "
                "Use an IANA name like 'America/New_York', 'Asia/Karachi', or 'UTC'."
            ),
        }
    except Exception as exc:
        return {"success": False, "result": None, "error": str(exc)}


# ---------------------------------------------------------------------------
# Quick self-test (run: python tools.py)
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=== get_weather ===")
    print(json.dumps(get_weather("Tokyo"), indent=2))
    print(json.dumps(get_weather(""), indent=2))          # error case

    print("\n=== calculate ===")
    print(json.dumps(calculate("2 ** 10 + sqrt(144)"), indent=2))
    print(json.dumps(calculate("1 / 0"), indent=2))       # division by zero
    print(json.dumps(calculate("__import__('os')"), indent=2))  # blocked

    print("\n=== get_time ===")
    print(json.dumps(get_time("Asia/Karachi"), indent=2))
    print(json.dumps(get_time("Invalid/Zone"), indent=2)) # error case
