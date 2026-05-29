# -- Google Calendar toolkit backing the Calendar agent --
from agno.tools.google.calendar import GoogleCalendarTools

from config import CALENDAR_ID, OAUTH_CREDENTIALS_FILE, OAUTH_TOKEN_FILE

# -- OAuth-authenticated Calendar toolkit for the configured calendar --
calendar_tools: GoogleCalendarTools = GoogleCalendarTools(
    credentials_path=OAUTH_CREDENTIALS_FILE,  # OAuth client (browser consent once)
    token_path=OAUTH_TOKEN_FILE,
    calendar_id=CALENDAR_ID,
)
