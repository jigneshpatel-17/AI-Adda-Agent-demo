# -- Google Sheets tools backing the Time Sheet agent --
import threading

from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

from config import SERVICE_ACCOUNT_FILE, SHEETS_SCOPES, UPDATES_SHEET_ID

# -- Sheet layout: A = Date (text), B = Update Description (bullets), C = Hours --
_RANGE = "A:C"
_DEFAULT_HOURS = 8

# -- Shared credentials + per-thread service (googleapiclient/httplib2 is NOT thread-safe) --
_sheets_creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SHEETS_SCOPES)
_local = threading.local()


# -- Return this thread's own Sheets client, building it on first use --
def _values():
    """Return a thread-local Sheets `values()` resource (one client per thread)."""
    service = getattr(_local, "service", None)
    if service is None:
        service = build("sheets", "v4", credentials=_sheets_creds, cache_discovery=False)
        _local.service = service
    return service.spreadsheets().values()


# -- Write rows back, forcing the date cell to stay text (no date-serial like 46171) --
def _write(svc, cell_range: str, rows: list[list]) -> None:
    """Update a range; prefix each date with ' so Sheets keeps it as text."""
    out = []
    for r in rows:
        r = list(r)
        if r and r[0] and not str(r[0]).startswith("'"):
            r[0] = f"'{r[0]}"
        out.append(r)
    svc.update(
        spreadsheetId=UPDATES_SHEET_ID,
        range=cell_range,
        valueInputOption="USER_ENTERED",
        body={"values": out},
    ).execute()


# -- Read every row from the Time Sheet --
def read_updates() -> str:
    """Read all rows from the Time Sheet (columns: Date, Update Description, Hours)."""
    try:
        rows: list[list[str]] = _values().get(spreadsheetId=UPDATES_SHEET_ID, range=_RANGE).execute().get("values", [])
    except Exception as e:
        return f"Error reading the Time Sheet: {e}"
    if not rows:
        return "Sheet is empty."
    return "\n".join(" | ".join(r) for r in rows)


# -- Append or merge an update for a date (one row per date) --
def add_update(date: str, description: str, hours: float = _DEFAULT_HOURS) -> str:
    """Log an update for a date with hours (default 8), merging into the existing row if present."""
    try:
        svc = _values()
        values: list[list[str]] = svc.get(spreadsheetId=UPDATES_SHEET_ID, range=_RANGE).execute().get("values", [])

        # find existing row for this date
        for i, row in enumerate(values):
            if row and row[0].strip() == date.strip():
                row_num = i + 1  # 1-based sheet row
                existing = row[1] if len(row) > 1 else ""
                merged = f"{existing}\n• {description}".strip()
                existing_hours = row[2] if len(row) > 2 and row[2] else hours
                _write(svc, f"A{row_num}:C{row_num}", [[date, merged, existing_hours]])
                return f"Appended to existing {date} row."

        # no row for this date -> add new
        svc.append(
            spreadsheetId=UPDATES_SHEET_ID,
            range=_RANGE,
            valueInputOption="USER_ENTERED",
            insertDataOption="INSERT_ROWS",
            body={"values": [[f"'{date}", f"• {description}", hours]]},
        ).execute()
        return f"Added {date} | {description} | {hours}h"
    except Exception as e:
        return f"Error writing to the Time Sheet: {e}"


# -- Remove a single bullet from a date's row (delete the row if it becomes empty) --
def remove_update(date: str, text: str) -> str:
    """Remove a bullet matching text from a date's row, deleting the row if empty."""
    try:
        svc = _values()
        values: list[list[str]] = svc.get(spreadsheetId=UPDATES_SHEET_ID, range=_RANGE).execute().get("values", [])

        for i, row in enumerate(values):
            if not (row and row[0].strip() == date.strip()):
                continue
            row_num = i + 1
            cell = row[1] if len(row) > 1 else ""
            hours = row[2] if len(row) > 2 and row[2] else _DEFAULT_HOURS
            lines = [ln for ln in cell.split("\n") if ln.strip()]
            kept = [ln for ln in lines if text.strip().lower() not in ln.lower()]
            if len(kept) == len(lines):
                return f"No update matching '{text}' on {date}."

            if kept:
                _write(svc, f"A{row_num}:C{row_num}", [[date, "\n".join(kept), hours]])
                return f"Removed '{text}' from {date} row."

            # no bullets left -> drop the whole row by rewriting the sheet
            remaining = [r for j, r in enumerate(values) if j != i]
            svc.clear(spreadsheetId=UPDATES_SHEET_ID, range=_RANGE).execute()
            if remaining:
                _write(svc, "A1", remaining)
            return f"Removed last update for {date}; row deleted."

        return f"No row found for {date}."
    except Exception as e:
        return f"Error updating the Time Sheet: {e}"
