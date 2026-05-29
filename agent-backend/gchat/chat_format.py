# -- Helpers to convert agent markdown into Google Chat formatting --
import re


# -- Convert standard markdown into Google Chat markup --
def to_chat_format(md: str) -> str:
    """Convert markdown bold, links, headers, and lists to Google Chat syntax."""
    # links [label](url) -> <url|label>
    md = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r"<\2|\1>", md)
    # bold **text** / __text__ -> *text*
    md = re.sub(r"\*\*([^*]+)\*\*", r"*\1*", md)
    md = re.sub(r"__([^_]+)__", r"*\1*", md)

    out: list[str] = []
    for line in md.split("\n"):
        # headers (# ...) -> bold line
        header = re.match(r"^\s*#{1,6}\s*(.+?)\s*$", line)
        if header:
            out.append(f"*{header.group(1)}*")
            continue
        # markdown bullets (*, +, -) -> • , preserving indentation
        line = re.sub(r"^(\s*)[*+-]\s+", r"\1• ", line)
        out.append(line)
    return "\n".join(out)


# -- Wrap reply text in the Workspace add-on Chat response envelope --
def chat_reply(text: str) -> dict:
    """Return a Google Chat card-action envelope for the given text."""
    return {
        "hostAppDataAction": {
            "chatDataAction": {
                "createMessageAction": {"message": {"text": to_chat_format(text)}}
            }
        }
    }
