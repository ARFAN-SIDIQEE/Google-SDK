from google.adk.agents.llm_agent import Agent
from google.adk.tools import google_search


root_agent = Agent(
    model='gemini-3.8-flash',
    name='root_agent',
    description='A helpful assistantthat can search the web',
    instruction=('Answer user questions to accurately',
                 "Use Google Search when you need curent information",
                 "or need to verify facts"),
                 tools=[google_search],
)
