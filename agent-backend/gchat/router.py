# -- FastAPI router exposing the Google Chat webhook --
from fastapi import APIRouter, Request

from gchat.chat_format import chat_reply, to_chat_format
from team.assistant_team import assistant_team

# -- Router mounted onto the AgentOS FastAPI app --
router: APIRouter = APIRouter()


# -- Typed phrases that wipe this space's history and the sender's memories --
_RESET_COMMANDS: set[str] = {"/reset", "/clear", "clear my history", "reset"}

# -- Registered Google Chat slash-command ID for /reset (must match Chat config) --
_RESET_COMMAND_ID: str = "1"


# -- Strip a leading bot @mention that Chat prepends in spaces --
def _strip_mention(text: str, annotations: list[dict]) -> str:
    """Remove the bot's @mention prefix from a space message."""
    for a in annotations:
        if a.get("type") == "USER_MENTION":
            name = a.get("userMention", {}).get("user", {}).get("displayName", "")
            if name:
                text = text.replace(f"@{name}", "").strip()
    return text


# -- Delete this space's session history and the user's long-term memories --
def _clear_history(session_id: str | None, user_id: str | None) -> str:
    """Wipe the team's session for this space and the sender's stored memories."""
    db = assistant_team.db
    if session_id:
        db.delete_session(session_id, user_id=user_id)
    if user_id:
        memories = db.get_user_memories(user_id=user_id)
        ids = [m.memory_id for m in memories if m.memory_id]
        if ids:
            db.delete_user_memories(ids, user_id=user_id)
    return "History cleared. I won't remember our previous conversation."


# -- Google Chat webhook: route messages to the assistant team --
@router.post("/googlechat")
async def google_chat(request: Request) -> dict:
    """Receive Google Chat events and respond using the assistant team."""
    event = await request.json()
    chat = event.get("chat")

    # -- Legacy Chat API format fallback ({"type":"MESSAGE","message":{...}}) --
    if not chat:
        if event.get("type") == "ADDED_TO_SPACE":
            return {"text": "Assistant here. Ask me anything."}
        if event.get("type") != "MESSAGE":
            return {}
        text = event.get("message", {}).get("text", "").strip()
        if not text:
            return {}
        result = await assistant_team.arun(text)
        return {"text": to_chat_format(result.content)}

    # -- New Workspace add-on format --
    if "addedToSpacePayload" in chat:
        return chat_reply("Assistant here. Ask me anything.")

    # -- A slash command and a normal message arrive under different payload keys --
    payload = chat.get("messagePayload") or chat.get("appCommandPayload")
    if not payload:
        return {}

    message = payload.get("message", {})
    text = _strip_mention((message.get("text") or "").strip(), message.get("annotations", []))

    # -- Tie memory to the Chat space (session) and sender (user) --
    session_id = payload.get("space", {}).get("name") or message.get("thread", {}).get("name")
    user_id = message.get("sender", {}).get("email")

    # -- Reset via registered slash command or typed phrase --
    command_id = str(message.get("appCommandMetadata", {}).get("appCommandId", ""))
    if command_id == _RESET_COMMAND_ID or text.lower() in _RESET_COMMANDS:
        return chat_reply(_clear_history(session_id, user_id))

    if not text:
        return chat_reply("Empty message.")

    result = await assistant_team.arun(text, session_id=session_id, user_id=user_id)
    return chat_reply(result.content)
