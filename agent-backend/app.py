# -- Application entrypoint: assemble AgentOS and mount the Chat webhook --
from agno.os import AgentOS

from agents.calendar_agent import calendar_agent
from agents.sheets_agent import sheets_agent
from agents.web_agent import web_agent
from gchat.router import router
from team.assistant_team import assistant_team

# -- AgentOS exposing the agents and the coordinator team --
agent_os: AgentOS = AgentOS(
    agents=[web_agent, sheets_agent, calendar_agent],
    teams=[assistant_team],
)

# -- FastAPI app with the Google Chat router mounted --
app = agent_os.get_app()
app.include_router(router)


# -- Run the dev server with autoreload --
if __name__ == "__main__":
    agent_os.serve("app:app", reload=True)
