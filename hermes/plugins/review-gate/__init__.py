"""Review gate: no finished turn with edited files and no review.

Why: the Reviewer rule in SOUL.md is text and can be forgotten. post_tool_call notes the order of
file edits and review runs; pre_verify fires just before Hermes finishes a turn that edited code and
sends it back if nothing was reviewed after the last edit. It proves a review was started, not that
its answer was right. Way out, visible to the user: "Review skipped: <reason>" or "Not approved: <problem>".
"""
import json
import pathlib
import re

CONFIG = pathlib.Path.home() / ".ai-workbench" / "config.json"  # written by setup.py: models and strict projects
EDIT_TOOLS = {"write_file", "patch"}
# Briefs, results and scratch files. var/folders is where a Mac keeps its temporary files.
IGNORED = re.compile(r"[\\/](memories|temp|tmp|var[\\/]folders)[\\/]", re.I)
# Database, login and security work in a strict project needs the second reviewer.
SENSITIVE = re.compile(r"supabase[\\/]migrations|[\\/][\w-]*(auth|login|security|rls)[^\\/]*", re.I)
RUN = re.compile(r"\bhermes(?:\.exe)?\b.*\bchat\b(?=.*(?:-m|--model)[ =](\S+))(?=.*--reasoning[ =](\w+))", re.S)
EXIT_LINE = re.compile(r"^\W*(Review skipped|Not approved):\W*\S", re.I | re.M)
LEVELS = ["low", "medium", "high", "xhigh", "max", "ultra"]
_last: dict = {}  # session_id -> "edit", "reviewer" or "second", whichever came last


def config():
    try:
        return json.loads(CONFIG.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def reviewer_kind(command):
    """Return "reviewer", "second" or "" for a terminal command, using the models chosen in setup."""
    m = RUN.search(command)
    models = config().get("hermes_models") or {}
    if not m or not models:
        return ""
    model, effort = m.group(1).strip("\"'"), m.group(2).lower()
    level = LEVELS.index(effort) if effort in LEVELS else -1
    # Second first: without access to a second model, both jobs use one model and only the effort differs.
    for kind in ("second", "reviewer"):
        if model == models[kind]["id"] and level >= LEVELS.index(models[kind]["effort"]):
            return kind
    return ""


def needs_second(path):
    strict = config().get("strict_projects") or []
    return any(p and p.lower() in path.lower() for p in strict) and bool(SENSITIVE.search(path))


def note(tool_name="", args=None, session_id="", status="", **_):
    args = args if isinstance(args, dict) else {}
    if tool_name in EDIT_TOOLS and status not in ("error", "blocked"):
        if not IGNORED.search(str(args.get("path") or args.get("file_path") or "")):
            _last[session_id] = "edit"
    elif tool_name == "terminal":
        kind = reviewer_kind(str(args.get("command") or ""))
        if kind:
            _last[session_id] = kind


def gate(session_id="", attempt=0, final_response="", changed_paths=None, **_):
    paths = [str(p) for p in changed_paths or [] if not IGNORED.search(str(p))]
    if attempt >= 2 or not paths or EXIT_LINE.search(final_response or ""):
        return None
    last = _last.get(session_id)
    if last == "second" or (last == "reviewer" and not any(needs_second(p) for p in paths)):
        return None
    return {"action": "continue", "message": (
        "[review gate] You edited files and the right review was not started after the last edit. Run it now with the exact "
        "command in the Reviewer section of SOUL.md (database, login or security work in a strict project: the second reviewer). "
        "If this truly needs no review (small, or unfinished), end with a line \"Review skipped: <reason>\". If the round limit "
        "is reached, end with \"Not approved: <problem>\".")}


def register(ctx):
    ctx.register_hook("post_tool_call", note)
    ctx.register_hook("pre_verify", gate)
