"""Codex hook: a turn that changed files may not finish until a review was started.

Codex calls this after a tool runs, when a subagent starts or stops, and when a turn ends. It keeps its own
small record per session and does not read the transcript, because Codex does not promise a stable format for it.
It proves a review ran and what it answered, not that the answer was right. It asks at most twice per change.
Built from the Codex documentation and tested with made-up input, not yet inside a real Codex chat.
Way out, visible to the user: "Review skipped: <reason>" or "Not approved: <problem>".
Off switch: create ~/.ai-workbench/REVIEW_CHECK_OFF.
"""
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import review_gate as shared  # the same rules as the Claude check, copied here by setup.py

HOME = pathlib.Path.home() / ".ai-workbench"
STRICT = "strict-reviewer"
REVIEWERS = {"reviewer", "second-reviewer", STRICT}
PATCHED = re.compile(r"^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$", re.M)


def changed(data):
    """Return the text describing a change, or '' when this tool call changed nothing that matters."""
    tool, args = data.get("tool_name", ""), data.get("tool_input")
    command = str(args.get("command") or "") if isinstance(args, dict) else ""
    if tool == "apply_patch":
        paths = [str(pathlib.PurePath(data.get("cwd") or "", p.strip())) for p in PATCHED.findall(command)]
        return "\n".join(p for p in paths if not shared.IGNORED.search(p))
    text = shared.change_text(tool, args if isinstance(args, dict) else {})
    return f"{data.get('cwd') or ''}\n{text}" if text else ""


def needs_strict(text, cwd):
    strict = shared.strict_projects()
    if any(p in line.lower() for p in strict for line in text.split("\n") if shared.SENSITIVE_FILE.search(line)):
        return True
    return any(p in cwd.lower() for p in strict) and bool(shared.SENSITIVE_STEP.search(text) or shared.SENSITIVE_FILE.search(text))


def ships(data):
    """True for a command that only commits, pushes or deploys, so it adds nothing new to review."""
    args = data.get("tool_input")
    command = str(args.get("command") or "") if isinstance(args, dict) else ""
    return data.get("tool_name") == "Bash" and bool(shared.change_text("Bash", args)) and not shared.edits_file(command)


def main():
    if (HOME / "REVIEW_CHECK_OFF").exists():
        return print("{}")
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    name = re.sub(r"[^\w-]", "", str(data.get("session_id") or "unknown"))
    file = HOME / "state" / "codex" / f"{name}.json"
    # pending: a change has no review yet. strict: it needs the strict reviewer, until that one approves. verdict: the last reviewer's answer.
    s = {"pending": False, "strict": False, "kind": "", "verdict": "", "asked": 0}
    if file.exists():
        s |= json.loads(file.read_text(encoding="utf-8"))
    out = {}  # Codex expects JSON after a stop event, so an empty object means "nothing to say"
    event, before, agent = data.get("hook_event_name"), dict(s), data.get("agent_type")
    if event == "PostToolUse":
        text = changed(data)
        strict = bool(text) and needs_strict(text, str(data.get("cwd") or ""))
        approved = not s["pending"] and s["verdict"] == "APPROVED" and (not strict or s["kind"] == STRICT)
        if text and not (approved and ships(data)):
            s = {"pending": True, "strict": strict or (s["strict"] and s["verdict"] != "APPROVED"), "kind": "", "verdict": "", "asked": 0}
    elif event == "SubagentStart" and agent in REVIEWERS and (agent == STRICT or not s["strict"]):
        s |= {"pending": False, "kind": agent, "verdict": "", "asked": 0}
    elif event == "SubagentStop" and agent == s["kind"] and not s["pending"]:
        s["verdict"] = (shared.VERDICT.findall(data.get("last_assistant_message") or "") or [""])[-1]
    elif event == "Stop" and (s["pending"] or s["verdict"] == "CHANGES NEEDED"):
        if shared.EXIT_LINE.search(data.get("last_assistant_message") or ""):
            s |= {"pending": False, "strict": False, "kind": "", "verdict": "", "asked": 0}
        elif s["asked"] < 2:
            s["asked"] += 1
            who = "strict-reviewer (this is database, login or security work in a strict project)" if s["strict"] else "reviewer"
            why = (f"You changed something and the right review was not started after it. Spawn the custom agent {who} now on the finished change."
                   if s["pending"] else "The last review said CHANGES NEEDED. Fix the real problems and review again, within the round limits.")
            out = {"decision": "block", "reason": (
                f"[review check] {why} If it truly needs no review (small, or unfinished), end with a line \"Review skipped: "
                "<reason>\". If the round limit is reached, end with \"Not approved: <problem>\". The user reads that line.")}
    if s != before:
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(json.dumps(s), encoding="utf-8")
    if event in ("Stop", "SubagentStop"):
        print(json.dumps(out))


if __name__ == "__main__":
    try:
        main()
    except Exception as err:  # a broken check must not trap a session, but it must not be silent either
        print(json.dumps({"systemMessage": f"Review check could not run: {type(err).__name__}: {err}"}))
    sys.exit(0)
