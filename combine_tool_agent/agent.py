
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from dotenv import load_dotenv, load_dotenvKolkata
from google.adk.agents.llm_agent import Agent
from google.adk.code_executors import BuiltInCodeExecutor
from google.adk.tools import google_search
from google.adk.tools.langchain_tool import LangchainTool

from google.adk.models.google_llm import Gemini
from google.genai import types
from langchain_tavily import TavilySearch

MODEL = 'gemini-3.5-flash'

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
#3 third party tool langchain tavily search ,warped for ADk

tavily_tool=LangchainTool(
  tool=TavilySearch(max_results=5,topic='general')
)

#4 Agent 

root_agent = Agent(
    model=MODEL, retry_options=retry_config,
    name="root_agent",
    description=(
       "A help full assisstent that can search the web ,run python code "
       'and tell the time anywhere'),
    instruction=(
       'Answere question accuracy .\n'
       '- Use Google Search fro current information and quick checks.\n'
       '- Use the Tavily search tool when you need more details results'
       'multiple sources or ehen Google  Sesrch did not give enough'
       '- write and run pyton code for calculations or data analysis '
        "You tell users the current time and date for any city or country. "
        "Translate a place name into an IANA time zone yourself "
        '(e.g. "New York" -> "America/New_York") and call get_current_time. '
        "If the return status is 'error', explain the problem and ask the user"
        " to clarify."
    ),
    tools=[google_search,tavily_tool,get_current_time],
    code_executor=BuiltInCodeExecutor(),
    #exccute goes here ,not 
    generate_content_config=types.GenerateContentConfig(
      tool_config=types.ToolConfig(include_server_side_tool_invocations=True)
    ),
)
