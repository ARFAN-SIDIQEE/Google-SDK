
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
import os

from dotenv import load_dotenv

from google.adk.agents.llm_agent import Agent
from google.adk.code_executors import BuiltInCodeExecutor
from google.adk.tools import google_search
from google.adk.tools.langchain_tool import LangchainTool

from google.adk.models.google_llm import Gemini
from google.genai import types

from langchain_tavily import TavilySearch


# -----------------------------------------
# 1. Load environment variables
# -----------------------------------------

load_dotenv(Path(__file__).with_name(".env"), override=True)

# Gemini API authentication
if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError(
        "GOOGLE_API_KEY is missing from your .env file"
    )

# Tavily API authentication
if not os.getenv("TAVILY_API_KEY"):
    raise ValueError(
        "TAVILY_API_KEY is missing from your .env file"
    )


# -----------------------------------------
# 2. Gemini model configuration
# -----------------------------------------

MODEL = "gemini-3.5-flash-lite"

retry_config = types.HttpRetryOptions(
    attempts=3,
    initial_delay=2,
    exp_base=2,
    max_delay=30,
    http_status_codes=[429, 500, 503, 504],
)


# -----------------------------------------
# 3. Current time tool
# -----------------------------------------

def get_current_time(timezone: str) -> dict:
    """Get current date and time for an IANA timezone."""

    try:
        now = datetime.now(ZoneInfo(timezone))

        return {
            "status": "success",
            "timezone": timezone,
            "date": now.strftime("%Y-%m-%d"),
            "time": now.strftime("%H:%M:%S"),
            "weekday": now.strftime("%A"),
        }

    except ZoneInfoNotFoundError:
        return {
            "status": "error",
            "error_message": (
                f"Unknown timezone: {timezone}"
            ),
        }


# -----------------------------------------
# 4. Tavily search tool
# -----------------------------------------

tavily_search = TavilySearch(
    max_results=2,
    topic="general",
    tavily_api_key=os.environ["TAVILY_API_KEY"],
)

tavily_tool = LangchainTool(tool=tavily_search)


# -----------------------------------------
# 5. Root agent
# -----------------------------------------

root_agent = Agent(

    model=Gemini(
        model=MODEL,
        retry_options=retry_config,
    ),

    name="root_agent",

    description=(
        "A helpful AI assistant that can search "
        "the web, execute Python code, and tell time "
        "anywhere in the world."
    ),

    instruction="""
    You are a helpful AI assistant.

    Follow these instructions:

    1. Answer questions accurately and clearly.

    2. Use Google Search for current information
       and quick web searches.

    3. Use Tavily Search when more detailed
       information or multiple sources are needed.

    4. Use Python code for calculations
       and data analysis.

    5. When the user asks for the current time,
       identify the correct IANA timezone.

    6. Call get_current_time with that timezone.

    7. If the timezone tool returns an error,
       explain the problem and ask the user
       to clarify the location.

    8. Never invent current information.
    """,

    tools=[
        google_search,
        tavily_tool,
        get_current_time,
    ],

    code_executor=BuiltInCodeExecutor(),

    generate_content_config=types.GenerateContentConfig(
        tool_config=types.ToolConfig(
            include_server_side_tool_invocations=True
        )
    ),
)
