"""Stop hook: Claude may not finish a turn that changed something until the change was reviewed.

Why: written rules can be forgotten, so this makes sure the review step is not
missed. It reads the session transcript and checks what really happened:
  change after the last review was started  -> keep working: run the reviewer
  reviewer said CHANGES NEEDED, nothing new -> keep working: fix it, or tell the user
  review running, or approved               -> may finish
Way out, always visible to the user: a line "Review skipped: <reason>" or "Not approved: <problem>".

Limits: it proves a review ran, not that the review was right. It sees shell edits only through the
patterns below. It asks at most twice per change, so it can never trap a session.
Off switch: create ~/.claude/learning/REVIEW_GATE_OFF.
"""
import json
import pathlib
import re
import sys

BASE = pathlib.Path.home() / ".claude" / "learning"
STATE = BASE / "state" / "review-gate"
CONFIG = pathlib.Path.home() / ".ai-workbench" / "config.json"  # written by setup.py, shared by all three checks
REVIEWERS = {"reviewer", "second-reviewer"}
EDIT_TOOLS = {"Edit", "Write", "NotebookEdit"}
# Notes, logs and scratch files are bookkeeping, not work to review.
IGNORED = re.compile(r"[\\/](memory|learning[\\/](state|changelog\.md|proposals\.md)|scratchpad)\b", re.I)
SHELL_BIG = re.compile(r"\bgit\s+(commit|push|merge)\b|\bgh\s+pr\s+(create|merge)\b|\bsupabase\s+(db\s+push|functions\s+deploy)\b")
SHELL_EDIT = re.compile(r"\bsed\s+-i|\bSet-Content\b|\bOut-File\b|\btee\s")
REDIRECT = re.compile(r"(?<![0-9&<>=-])>>?\s*(?!/dev/null|&|\$null)[\"'~$./\w]")
SCRIPT_EDIT = re.compile(r"\bwrite_(bytes|text)\(|\bopen\([^)\n]*,\s*['\"][wa]")  # inside python code, so read the whole command
QUOTED = re.compile(r'"(?:\\.|[^"\\])*"|\'[^\']*\'')
MCP_CHANGE = re.compile(r"__(apply_migration|deploy_edge_function|merge_branch)$")
# Database, login and security work in a strict project needs the second reviewer.
SENSITIVE_FILE = re.compile(r"supabase[\\/]migrations|[\\/][\w-]*(auth|login|security|rls)[^\\/]*", re.I)
SENSITIVE_STEP = re.compile(r"\bsupabase\s+db\s+push\b|__apply_migration$", re.M)
HEREDOC = re.compile(r"<<-?\s*['\"]?(\w+)['\"]?([^\n]*)\n.*?^\1$", re.S | re.M)
EXIT_LINE = re.compile(r"^\W*(Review skipped|Not approved):\W*\S", re.I | re.M)
VERDICT = re.compile(r"VERDICT:\s*(APPROVED|CHANGES NEEDED)")


def strict_projects():
    """Parts of folder names listed as strict_projects in ~/.ai-workbench/config.json, in lower case."""
    try:
        return [p.lower() for p in json.loads(CONFIG.read_text(encoding="utf-8")).get("strict_projects", []) if p]
    except (OSError, ValueError):
        return []


def blocks(entry):
    content = (entry.get("message") or {}).get("content")
    if isinstance(content, str):
        return [{"type": "text", "text": content}]
    return [b for b in content or [] if isinstance(b, dict)]


def edits_file(cmd):
    """A ">" inside quotes or a here-document is text or a comparison, not a file being written."""
    plain = HEREDOC.sub(r"<<\2", cmd)
    return bool(SCRIPT_EDIT.search(cmd) or SHELL_EDIT.search(plain) or REDIRECT.search(QUOTED.sub('""', plain)))


def change_text(name, args):
    """Return the text describing a change, or '' when this tool call changed nothing that matters."""
    if name in EDIT_TOOLS:
        path = str(args.get("file_path") or args.get("notebook_path") or "")
        return "" if IGNORED.search(path) else path
    if name in ("Bash", "PowerShell"):
        cmd = str(args.get("command") or "")
        plain = HEREDOC.sub(r"<<\2", cmd)  # text written into a file is not a command that ran
        if SHELL_BIG.search(plain) or (edits_file(cmd) and not IGNORED.search(cmd)):
            return plain
    return name if MCP_CHANGE.search(name) else ""


def read(path):
    """Walk the transcript once and return (change position, its text, review position, reviewer, verdict)."""
    change = review = explained = 0
    text = reviewer = verdict = ""
    calls, agents = {}, {}
    for pos, line in enumerate(open(path, encoding="utf-8", errors="replace"), 1):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") not in ("user", "assistant") or e.get("isSidechain"):
            continue
        # Background-task notices are also plain "user" rows; only a message the user typed starts new work.
        human = (e.get("origin") or {}).get("kind", "human") == "human"
        if e["type"] == "user" and human and not e.get("isMeta") and not any(b.get("type") == "tool_result" for b in blocks(e)):
            if not e.get("isCompactSummary") and "<agent-message" not in json.dumps(e.get("message")):
                # A new message from the user starts a new piece of work. After CHANGES NEEDED the old text stays, so a
                # later fix still needs the same kind of reviewer.
                change, text = 0, text if verdict == "CHANGES NEEDED" else ""
        for b in blocks(e):
            if b.get("type") == "tool_use":
                name, args = b.get("name", ""), b.get("input") or {}
                kind = args.get("subagent_type") if name == "Agent" else agents.get(args.get("to")) if name == "SendMessage" else None
                if kind in REVIEWERS:
                    calls[b.get("id")] = kind
                    review, reviewer, verdict = pos, kind, ""
                elif change_text(name, args):
                    plain = change_text(name, args)
                    ship = name in ("Bash", "PowerShell") and SHELL_BIG.search(plain) and not edits_file(str(args.get("command") or ""))
                    right = reviewer == "second-reviewer" or not SENSITIVE_STEP.search(plain)
                    if ship and right and verdict == "APPROVED" and review > change:
                        continue  # committing or pushing exactly what was approved is not a new change
                    change, text = pos, (text + "\n" + change_text(name, args))[-20000:]
            elif b.get("type") == "tool_result" and b.get("tool_use_id") in calls:
                m = re.search(r"agentId: (\w+)", json.dumps(b.get("content")))
                if m:
                    agents[m.group(1)] = calls[b["tool_use_id"]]
            elif b.get("type") == "text" and e["type"] == "assistant":
                if EXIT_LINE.search(b.get("text", "")):
                    explained = pos  # already told the user about everything up to here; do not ask again
            elif b.get("type") == "text":
                m = re.search(r'<agent-message from="(\w+)', b.get("text", ""))
                v = VERDICT.findall(b.get("text", ""))
                if m and v and m.group(1) in agents:
                    verdict = v[-1]
    if explained > max(change, review):
        return 0, "", 0, "", ""
    return change, text, review, reviewer, verdict


def problem(path):
    change, text, review, reviewer, verdict = read(path)
    strict = strict_projects()
    in_strict = [line for line in text.split("\n") if any(p in line.lower() for p in strict) and SENSITIVE_FILE.search(line)]
    sensitive = bool(in_strict or (any(p in str(path).lower() for p in strict) and SENSITIVE_STEP.search(text)))
    need = "second-reviewer" if sensitive else "reviewer"
    if change and change > review:
        return change, f"You changed something and no review was started after it. Run {need} now on the finished change."
    if change and sensitive and reviewer != "second-reviewer":
        return change, "This is database, login or security work in a strict project: it needs second-reviewer, not reviewer."
    if verdict == "CHANGES NEEDED":
        return review, "The last review said CHANGES NEEDED. Fix the real problems and review again, within the round limits."
    return 0, ""


def main():
    if (BASE / "REVIEW_GATE_OFF").exists():
        return
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    pos, why = problem(data["transcript_path"])
    if not why or EXIT_LINE.search(data.get("last_assistant_message") or ""):
        return
    sid = re.sub(r"[^\w-]", "", str(data.get("session_id") or "unknown"))
    f = STATE / sid
    seen = f.read_text().split() if f.exists() else []
    count = int(seen[1]) if len(seen) == 2 and seen[0] == str(pos) else 0
    if count >= 2:
        return
    STATE.mkdir(parents=True, exist_ok=True)
    f.write_text(f"{pos} {count + 1}")
    print(json.dumps({"decision": "block", "reason": (
        f"[review gate] {why} The rule is in ~/.claude/rules/skill-router.md. If this change truly needs no review "
        "(small, or the work is still unfinished), end with a line \"Review skipped: <reason>\". If the round limit "
        "is reached, end with \"Not approved: <open problem>\". The user reads that line, so be honest and plain.")}))


if __name__ == "__main__":
    try:
        main()
    except Exception as err:  # a broken gate must not trap a session, but it must not be silent either
        print(json.dumps({"systemMessage": f"Review gate could not run: {type(err).__name__}: {err}"}))
    sys.exit(0)
