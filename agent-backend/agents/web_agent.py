# -- Web search agent (Gemini native Google Search grounding) --
from agno.agent.agent import Agent
from agno.models.google import Gemini

from config import MODEL_ID, get_db
from prompts.web_prompt import WEB_INSTRUCTIONS, WEB_ROLE

# -- Agent that answers general questions using Gemini's built-in Google Search --
web_agent: Agent = Agent(
    name="Web Agent",
    role=WEB_ROLE,
    model=Gemini(id=MODEL_ID, search=True),  # grounding via Google Search (no extra key, no rate limit)
    instructions=WEB_INSTRUCTIONS,
    db=get_db(),
    add_datetime_to_context=True,
    add_history_to_context=True,
    num_history_runs=5,
    markdown=True,
)
