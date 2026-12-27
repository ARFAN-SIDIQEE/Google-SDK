# from google.adk.agents.llm_agent import Agent
# from google.adk.tools.langchain_tool import LangchainTool
# from langchain_tavily import TavilySearch 

# #1. create a langchain tavily tool
# tavily_search = TavilySearch(
#     max_results=5,
#     topic='general',
# )
# #2. wrap it so ADK can use it 
# tavily_tool = LangchainTool(tool=tavily_search)

# #3 . Give it to an agent like any other tool


# root_agent = Agent(
#     model='gemini-3.5-flash',
#     name='root_agent',
#     description='A helpful assistant that can search the web',
#     instruction=(
#                 'Answer user questions to the best of your knowledge'
#                  'Use the tavily search tool when you need current information'
#                  'or need to verify facts'
#                  ),
#                  tools=[tavily_tool],
# )

import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.adk.agents.llm_agent import Agent
from google.adk.models.google_llm import Gemini
from google.adk.tools.langchain_tool import LangchainTool
from langchain_tavily import TavilySearch

load_dotenv()

CANDIDATE_MODELS = [
    'gemini-2.5-flash',
    'gemini-2.5-flash-lite',
    'gemini-3.8-flash',
    'gemini-3.5-flash',
]


def pick_live_model() -> str:
  client = genai.Client(api_key=os.environ.get('GOOGLE_API_KEY'))
  for model_id in CANDIDATE_MODELS:
    try:
      client.models.generate_content(model=model_id, contents='ping')
      print(f'[OK] Using live model: {model_id}')
      return model_id
    except Exception as exc:
      print(f'[SKIP] {model_id} -> {type(exc).__name__}: {exc}')
  return CANDIDATE_MODELS[-1]


retry_config = types.HttpRetryOptions(
    attempts=5,
    initial_delay=1,
    exp_base=2,
    max_delay=20,
    http_status_codes=[429, 500, 503, 504],
)

# 1. Create a LangChain Tavily tool
tavily_search = TavilySearch(
    max_results=5,
    topic='general',
)

# 2. Wrap it so ADK can use it
tavily_tool = LangchainTool(tool=tavily_search)

# 3. Give it to the agent with live model selection and retries
root_agent = Agent(
    model=Gemini(model=pick_live_model(), retry_options=retry_config),
    name='root_agent',
    description='A helpful assistant that can search the web',
    instruction=(
        'Answer user questions to the best of your knowledge. '
        'Use the tavily search tool when you need current information '
        'or need to verify facts.'
    ),
    tools=[tavily_tool],
)
