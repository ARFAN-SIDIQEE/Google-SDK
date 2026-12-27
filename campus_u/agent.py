from google.adk.agents.llm_agent import Agent
from google.adk.agents.llm_agent import liteLlm

root_agent = Agent(
    model=liteLlm(model='openai/gpt-4o'),
    name='root_agent',
    description='A helpful assistant for user questions.',
    instruction='Answer user questions to the best of your knowledge',
)
