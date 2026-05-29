# -- Google Calendar agent (event CRUD via OAuth) --
from agno.agent.agent import Agent
from agno.models.google import Gemini

from config import MODEL_ID, get_db
from prompts.calendar_prompt import CALENDAR_INSTRUCTIONS, CALENDAR_ROLE
from tools.calendar_tools import calendar_tools

# -- Agent that manages Google Calendar events for the configured calendar --
calendar_agent: Agent = Agent(
    name="Calendar Agent",
    role=CALENDAR_ROLE,
    model=Gemini(id=MODEL_ID),
    tools=[calendar_tools],
    instructions=CALENDAR_INSTRUCTIONS,
    db=get_db(),
    add_datetime_to_context=True,
    add_history_to_context=True,
    num_history_runs=5,
    markdown=True,
)
