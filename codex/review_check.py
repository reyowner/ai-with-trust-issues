"""Codex hook: a turn that changed files may not finish until a review was started.

Codex calls this after a tool runs, when a subagent starts or stops, and when a turn ends. It keeps its own
small record per session and does not read the transcript, because Codex does not promise a stable format for it.
It proves a review ran and what it answered, not that the answer was right. It asks at most twice per change, and again after
each new message from the user, until the right review of the change ran or the user was told why not.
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
BACKUP = "backup-reviewer"
REVIEWERS = {"reviewer", "second-reviewer", STRICT, BACKUP}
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


def names(data, text):
    """How a change is named: its files, or the start of the command."""
    return text.split("\n") if data.get("tool_name") == "apply_patch" else [shared.label(data.get("tool_name"), data.get("tool_input") or {}, text)]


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


def plain(name):
    """GPT-6.3 Astra and gpt-6.3-astra are the same model."""
    return re.sub(r"[^a-z0-9]", "", name.lower())


def answer(s, agent, text, start):
    """Use one reviewer's answer. Reviews can overlap: every "no" counts, and a "yes" from a run started before the last "no" cannot close it."""
    v = shared.verdict_of(text)
    if v != "NONE" and agent in ("second-reviewer", STRICT):
        model = re.search(r"REVIEWER:(.+)", text)
        v = "NO MODEL" if not model else v if plain(shared.SECOND_ID) in plain(model.group(1)) else "OTHER MODEL"
    if v == shared.CN:
        s["fails"] += agent == "reviewer" and start > s["last_no"]  # two separate reviews side by side are not two rounds
        s["step"] += 1
        s |= {"last_no": s["step"], "verdict": v, "need": s["need"] or s["fails"] >= 2 or agent != "reviewer"}
        return
    if start < s["last_no"]:
        return
    if v == "APPROVED" and agent == BACKUP:
        v = "FALLBACK"
    elif v == "APPROVED" and agent == "reviewer" and s["need"]:
        v = "THIRD ROUND"
    elif v == "APPROVED":
        s |= {"need": False, "fails": 0, "edits": [e for e in s["edits"] if e[0] >= start]}
    if start == s["current"]:
        s["verdict"] = v


HELP = (" If second-reviewer cannot run (error, limit used up, or it would cost credits; ask the user when that is unclear), spawn backup-reviewer instead and put "
        "this line in your final answer: \"Second reviewer could not run: <reason>. {{BACKUP}} {{BACKUP_EFFORT}} checked this instead.\"")


def missing(s):
    """What still has to happen before the turn may end, or ""."""
    v = "" if s["pending"] else s["verdict"]
    if not s["pending"] and not v and not (s["need"] and s["kind"] in ("reviewer", "")):
        return ""  # nothing changed, or the review is running
    if s["strict"] and v in ("NONE", "NO MODEL", "OTHER MODEL"):
        return ("strict-reviewer gave no \"VERDICT:\" line, did not name its model in a \"REVIEWER:\" line, or was another model. Ask it for both lines once. If the right "
                "model cannot run, end with \"Not approved: paused. Nothing is running. Next: you, <what the user must do so the second reviewer can run>\".")
    if s["strict"] and (s["pending"] or v != "APPROVED"):
        return ("Spawn the custom agent strict-reviewer (this is database, login or security work in a strict project) now on the finished change. "
                "There is no backup for it: if it cannot run, end with \"Not approved: paused. Nothing is running. Next: you, <what the user must do so the second reviewer can run>\".")
    if s["need"]:
        if v == "FALLBACK":
            return "The backup reviewer approved. Tell the user in its own line: \"Second reviewer could not run: <reason>. {{BACKUP}} {{BACKUP_EFFORT}} checked this instead.\""
        if v == "OTHER MODEL":
            return "Another model answered as second-reviewer, so the second reviewer has not checked this." + HELP
        if v in ("NONE", "NO MODEL"):
            return "The last reviewer gave no \"VERDICT:\" line, or did not name its model in a \"REVIEWER:\" line. Ask it for both." + (HELP if s["kind"] == "second-reviewer" else "")
        return ("The reviewer did not approve in two rounds, or the second reviewer asked for changes. If those answers were for the same review, spawn second-reviewer "
                "now on the open problems and every fix since, even when everything looks fixed." + HELP)
    if s["pending"]:
        return "You changed something and the right review was not started after it. Spawn the custom agent reviewer now on the finished change."
    if v == shared.CN:
        return "The last review said CHANGES NEEDED. Fix the real problems and review again, within the round limits."
    if v in ("NONE", "NO MODEL", "OTHER MODEL"):
        return "The last reviewer gave no \"VERDICT:\" line, did not name its model in a \"REVIEWER:\" line, or was another model. Ask it again."
    return ""


def main():
    if (HOME / "REVIEW_CHECK_OFF").exists():
        return print("{}")
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    name = re.sub(r"[^\w-]", "", str(data.get("session_id") or "unknown"))
    file = HOME / "state" / "codex" / f"{name}.json"
    # pending: a change has no review yet. strict: it needs the strict reviewer, until that one approves. verdict: the last answer.
    # fails: rounds in which reviewer said no. need: only the second reviewer, the backup or the user can close it. told: the user knows.
    # edits: [step, name, skipped] of every change since the last approved review started.
    fresh = {"pending": False, "strict": False, "kind": "", "verdict": "", "asked": 0, "fails": 0, "need": False, "told": False,
             "step": 0, "last_no": 0, "current": 0, "starts": {}, "edits": []}
    s = dict(fresh)
    if file.exists():
        s |= json.loads(file.read_text(encoding="utf-8"))
    out = {}  # Codex expects JSON after a stop event, so an empty object means "nothing to say"
    event, before, agent = data.get("hook_event_name"), json.dumps(s), data.get("agent_type")
    run = str(data.get("agent_id") or agent)  # two reviewers of one kind can run at the same time
    if event == "PostToolUse":
        text = changed(data)
        strict = bool(text) and needs_strict(text, str(data.get("cwd") or ""))
        approved = not s["pending"] and s["verdict"] in ("APPROVED", "FALLBACK") and (not strict or s["kind"] == STRICT)
        if text and not (approved and ships(data)):
            s |= {"pending": True, "strict": strict or (s["strict"] and not (approved and s["kind"] == STRICT)), "verdict": "", "asked": 0, "told": False,
                  "edits": s["edits"] + [[s["step"], n, False] for n in names(data, text)]}
    elif event == "UserPromptSubmit" and not s["need"] and any(not e[2] for e in s["edits"]):
        s |= {"asked": 0, "told": False}  # still open: ask again after this message
    elif event == "SubagentStart" and agent in REVIEWERS and (agent == STRICT or not s["strict"]):
        s["step"] += 1
        s["starts"] = {**s["starts"], run: s["step"]}
        s |= {"current": s["step"], "pending": False, "kind": agent, "verdict": "", "asked": 0, "told": False}
    elif event == "SubagentStop" and run in s["starts"] and (agent == STRICT or not s["strict"]):
        answer(s, agent, data.get("last_assistant_message") or "", s["starts"][run])
    elif event == "Stop":
        final = data.get("last_assistant_message") or ""
        if s["verdict"] == "FALLBACK" and not s["strict"] and shared.FALLBACK_LINE.search(final):
            s |= {"verdict": "APPROVED", "need": False, "fails": 0, "edits": [e for e in s["edits"] if e[0] >= s["current"]]}
        why = missing(s)
        skipped, refused = shared.SKIPPED.search(final), re.search(r"^\W*Not approved:\W*\S", final, re.I | re.M)
        # While the second reviewer is needed, a line to the user is enough only after this check has asked once.
        if why and ((skipped and not s["need"]) or (refused and (s["asked"] or not s["need"]))):
            paused = shared.PAUSED.search(final)
            edits = s["edits"] if paused else [[*e[:2], True] for e in s["edits"]]
            s = {**(s if skipped or paused else fresh), "told": bool(skipped or paused), "edits": edits}
            if skipped:
                s |= {"pending": False, "strict": False, "kind": "", "verdict": ""}
        elif why and s["asked"] < 2 and not s["told"]:
            s["asked"] += 1
            last = (" This is the last time I ask before the next message. If it still gets no review, end with a line \"Not reviewed yet: <the files>\"."
                    if s["asked"] == 2 and not s["need"] and shared.named(s["edits"]) else "")
            out = {"decision": "block", "reason": f"[review check] {why}{shared.named(s['edits'])}{last} " + (
                "\"Review skipped:\" does not count here. If the second reviewer and the backup used their 3 rounds together, neither can run, the work is paused, or the "
                "user skipped the second reviewer, end with \"Not approved: <open problem>\", \"Not approved: paused. <what is running, or Nothing is running>. Next: <you or me>, <what>\" or \"Not approved: the user "
                "skipped the second reviewer: '<their exact words>'\", and name the fixes nobody checked." if s["need"] else
                "If it truly needs no review (small, or unfinished), end with a line \"Review skipped: <reason>\". If the work waits on something, end with "
                "\"Not approved: paused. <what is running, or Nothing is running>. Next: <you or me>, <what>\".")}
        elif why and s["asked"] == 2 and not s["told"] and (s["need"] or shared.named(s["edits"])):  # two asks were ignored: show it once, instead of going quiet
            s["asked"] = 3
            out = {"systemMessage": f"[review check]{shared.named(s['edits'])} " + (
                "The second reviewer still has to check this." if s["need"] else "I will ask again after your next message.")}
    if json.dumps(s) != before:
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
