from langchain.agents import create_agent
from tools.tools import lookup_order, create_ticket
from src.llm import llm
from src.prompt import SYSTEM_PROMPT


tools=[lookup_order,create_ticket]

agent=create_agent(
    model=llm,
    tools=tools,
    system_prompt=SYSTEM_PROMPT,
)
