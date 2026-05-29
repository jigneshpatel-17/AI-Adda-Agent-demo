# -- Coordinator team routing requests to member agents --
from agno.models.google import Gemini
from agno.team import Team

from agents.calendar_agent import calendar_agent
from agents.sheets_agent import sheets_agent
from agents.web_agent import web_agent
from config import MODEL_ID, get_db
from prompts.team_prompt import TEAM_INSTRUCTIONS

# -- Team that delegates to web / sheets / calendar agents and keeps memory --
assistant_team: Team = Team(
    name="Assistant Team",
    members=[web_agent, sheets_agent, calendar_agent],
    model=Gemini(id=MODEL_ID),
    instructions=TEAM_INSTRUCTIONS,
    db=get_db(),
    add_datetime_to_context=True,
    add_history_to_context=True,
    num_history_runs=5,
    enable_user_memories=True,
    markdown=True,
)
