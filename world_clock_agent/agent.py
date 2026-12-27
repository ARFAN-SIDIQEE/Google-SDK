# #from google.adk.agents.llm_agent import Agent

# from datetime import datetime, timezone
# from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

# from google.adk.agents.llm_agent import Agent

# def get_current_time(timezone: str)->dict:
#     """Get the current date and time  in a given time zone .
    
#     Use this whenever the user asks what time it is somewhere.

#     Args:
#         timezone: An IANA time zone 
#         name, e.g. "America/New_York", "Europe/London", "Asia/Tokyo"or
#         "Asia/Kolkata".

#     Returns:
#         A dict with "status"("success" or "error") . on success it also has 
#         "timezone ","date","time" and "weekday".on error is has "error message".

#     """
#     try:
#         now = datetime.now(ZoneInfo(timezone))
#     except ZoneInfoNotFoundError:
#         return {
#             "status": "error",
#             "error_message": f"Unknown timezone '{timezone}'. Use an IANA name like 'America/New_York' or 'Europe/London'.",
#         }

#     return {
#         "status": "success",
#         "timezone": timezone,
#         "date": now.strftime("%Y-%m-%d"),
#         "time": now.strftime("%H:%M:%S"),
#         "weekday": now.strftime("%A"),
#     }

# root_agent = Agent(
#     model="gemini-3.5-flash",
#     name="clock_agent",
#     description="Tell me the current time and date anywhere in the world",
#     instruction=(
#         "You tell users the current time and date for any city or country. "
#         "Translate a place name into an IANA time zone yourself "
#         '(e.g. "New York" -> "America/New_York") and call get_current_time. '
#         "If the return status is 'error', explain the problem and ask the user to clarify."
#     ),
#     tools=[get_current_time],
# )from datetime import datetime
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from dotenv import load_dotenv, load_dotenvKolkata
from google.adk.agents.llm_agent import Agent
from google.adk.models.google_llm import Gemini
from google.genai import types

load_dotenv(Path(__file__).with_name(".env"), override=True)

retry_config = types.HttpRetryOptions(
    attempts=5,
    initial_delay=1,
    exp_base=2,
    max_delay=20,
    http_status_codes=[429, 500, 503, 504],
)


def get_current_time(timezone: str) -> dict:
  """Get the current date and time in a given time zone.

    Use this whenever the user asks what time it is somewhere.

    Args:
        timezone: An IANA time zone name, e.g. "America/New_York",
            "Europe/London", "Asia/Tokyo", or "Asia/Kolkata".

    Returns:
        A dict with "status" ("success" or "error"). On success it also has
        "timezone", "date", "time", and "weekday". On error it has
        "error_message".
    """
  try:
    now = datetime.now(ZoneInfo(timezone))
  except ZoneInfoNotFoundError:
    return {
        "status": "error",
        "error_message": (
            f"Unknown timezone '{timezone}'. Use an IANA name like "
            "'America/New_York' or 'Europe/London'."
        ),
    }

  return {
      "status": "success",
      "timezone": timezone,
      "date": now.strftime("%Y-%m-%d"),
      "time": now.strftime("%H:%M:%S"),
      "weekday": now.strftime("%A"),
  }


root_agent = Agent(
    model=Gemini(model="gemini-3.5-flash-lite", retry_options=retry_config),
    name="clock_agent",
    description="Tell me the current time and date anywhere in the world",
    instruction=(
        "You tell users the current time and date for any city or country. "
        "Translate a place name into an IANA time zone yourself "
        '(e.g. "New York" -> "America/New_York") and call get_current_time. '
        "If the return status is 'error', explain the problem and ask the user"
        " to clarify."
    ),
    tools=[get_current_time],
)
