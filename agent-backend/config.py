# -- Shared configuration, paths, and constants for the agent backend --
import os
from pathlib import Path

from agno.db.sqlite import SqliteDb
from dotenv import load_dotenv

# -- Load environment variables from the project-root .env --
load_dotenv()

# -- Project paths (secrets and db live at the repo root, not inside this package) --
BASE_DIR: Path = Path(__file__).resolve().parent
ROOT_DIR: Path = BASE_DIR.parent


def _path(env_value: str, default: Path) -> str:
    """Resolve a path from env (absolute or relative to ROOT_DIR), else default."""
    if not env_value:
        return str(default)
    p = Path(env_value)
    return str(p if p.is_absolute() else ROOT_DIR / p)


SERVICE_ACCOUNT_FILE: str = _path(os.getenv("SERVICE_ACCOUNT_FILE", ""), ROOT_DIR / "service.json")
OAUTH_CREDENTIALS_FILE: str = _path(os.getenv("OAUTH_CREDENTIALS_FILE", ""), ROOT_DIR / "credentials.json")
OAUTH_TOKEN_FILE: str = _path(os.getenv("OAUTH_TOKEN_FILE", ""), ROOT_DIR / "token.json")
AGENT_DB_FILE: str = _path(os.getenv("AGENT_DB_FILE", ""), ROOT_DIR / "tmp" / "agents.db")

# -- Model and Google resource identifiers (sourced from .env) --
MODEL_ID: str = os.getenv("MODEL_ID", "gemini-3.1-flash-lite")
UPDATES_SHEET_ID: str = os.getenv("UPDATES_SHEET_ID", "")
CALENDAR_ID: str = os.getenv("CALENDAR_ID", "")
SHEETS_SCOPES: list[str] = os.getenv(
    "SHEETS_SCOPES", "https://www.googleapis.com/auth/spreadsheets"
).split(",")


# -- Build a SqliteDb handle bound to the shared agent database --
def get_db() -> SqliteDb:
    """Return a SqliteDb instance for agent/team session storage."""
    return SqliteDb(db_file=AGENT_DB_FILE)
