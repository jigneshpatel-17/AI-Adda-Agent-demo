# -- Time Sheet agent (read / add / remove daily updates) --
from agno.agent.agent import Agent
from agno.models.google import Gemini

from config import MODEL_ID, get_db
from prompts.sheets_prompt import SHEETS_INSTRUCTIONS, SHEETS_ROLE
from tools.sheets_tools import add_update, read_updates, remove_update

# -- Agent that manages the Time Sheet via the sheets tools --
sheets_agent: Agent = Agent(
    name="Sheets Agent",
    role=SHEETS_ROLE,
    model=Gemini(id=MODEL_ID),
    tools=[read_updates, add_update, remove_update],
    instructions=SHEETS_INSTRUCTIONS,
    db=get_db(),
    add_datetime_to_context=True,
    add_history_to_context=True,
    num_history_runs=5,
    markdown=True,
)
