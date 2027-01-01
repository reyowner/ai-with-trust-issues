"""Stop hook: Claude may not finish a turn that changed something until the change was reviewed.

Why: written rules can be forgotten, so this makes sure the review step is not missed. It reads the
session transcript and checks what really happened:
  change after the last review was started  -> keep working: run the reviewer
  reviewer said CHANGES NEEDED, nothing new -> keep working: fix it, or tell the user
  The reviewer did not approve in two rounds        -> the second reviewer must check next, even when everything looks fixed.
                                               The worker once closed such a review itself and missed a real problem.
  review running, or approved               -> may finish
Way out, always visible to the user: a line "Review skipped: <reason>" or "Not approved: <problem>". While the second reviewer is needed,
"Review skipped:" does not count, and "Not approved:" counts only after this check has asked once.
"Not approved: paused, ..." keeps the round count, so the user's answer does not end the need for the second reviewer.
Fallback: a new reviewer with effort {{BACKUP_EFFORT}}, only with a visible line "Second reviewer could not run: <reason>", never for
database, login or security work in a strict project.

An unreviewed edit stays open until the right review of it ran or the user was told why not (2026-12-31). Before, the next message
made this check forget it. Files changed since the last approved review started are named, skipped ones too.

Limits: it proves a review ran, not that the review was right. It sees shell edits only through the
patterns below. It asks at most twice per change, and that count starts again after each message from the user, so it can never trap a session. The same request for the second reviewer comes at most twice, and
then once more per message from the user that led to a change (2026-12-28: one wrong count came back in every turn). The second reviewer stays needed
all the same. Database, login and security work in a strict project is asked about on every change.
Off switch: create ~/.claude/learning/REVIEW_GATE_OFF.
"""
import json
import pathlib
import re
import sys
import zlib

BASE = pathlib.Path.home() / ".claude" / "learning"
STATE = BASE / "state" / "review-gate"
CONFIG = pathlib.Path.home() / ".ai-workbench" / "config.json"  # written by setup.py, shared by all three checks
SECOND_ID = "{{SECOND_ID}}"  # the second reviewer's model, filled in by setup.py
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
VERDICT = re.compile(r"VERDICT:\W*(\w+(?: \w+)?)", re.I)
MODEL = re.compile(r"REVIEWER:\s*`?([\w.-]+)")
SKIPPED = re.compile(r"^\W*Review skipped:\W*\S", re.I | re.M)
PAUSED = re.compile(r"^\W*Not approved:\W*paused\b", re.I | re.M)
FALLBACK_LINE = re.compile(r"^\W*Second reviewer could not run:\W*\S", re.I | re.M)
ENDED = re.compile(r"<task-id>(\w+)</task-id>.*?<status>(?!completed)\w+</status>", re.S)
LEADING_CD = re.compile(r"^(?:\s*cd\s[^&;\n]*(?:&&|;|\n)\s*)+")
CN = "CHANGES NEEDED"


def strict_projects():
    """Parts of folder names listed as strict_projects in ~/.ai-workbench/config.json, in lower case."""
    try:
        return [p.lower() for p in json.loads(CONFIG.read_text(encoding="utf-8")).get("strict_projects", []) if p]
    except (OSError, ValueError):
        return []


def blocks(entry):
    # What arrives while Claude is still working is stored as an attachment, not as a user message.
    late = entry.get("attachment") or {}
    content = late.get("prompt") if late.get("type") == "queued_command" else (entry.get("message") or {}).get("content")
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


def label(name, args, text):
    """How a change is named to the user and the reviewer: the file, or the start of the command."""
    if name in EDIT_TOOLS:
        return text
    command = LEADING_CD.sub("", str(args.get("command") or text))  # the folder says nothing about the change
    return f"`{' '.join(command.split())[:60]}`"


def named(edits):
    """The changes no review has covered, as one sentence. edits: [position, name, skipped]."""
    names = list(dict.fromkeys(e[1] for e in edits if not e[2]))
    skipped = [n for n in dict.fromkeys(e[1] for e in edits if e[2]) if n not in names]
    short = lambda x, n: ", ".join(x[-n:]) + (f" and {len(x) - n} more" if len(x) > n else "")
    return (f" Not reviewed yet: {short(names, 8)}." if names else "") + (
        f" Skipped earlier, tell the reviewer about these too: {short(skipped, 5)}." if names and skipped else "")


def verdict_of(text):
    """The last "VERDICT:" in an answer. Anything but a clear approval, such as "VERDICT: Fixes", means changes are needed."""
    found = VERDICT.findall(text)
    return "NONE" if not found else "APPROVED" if found[-1].lower().startswith("approved") else "CHANGES NEEDED"


def is_sensitive(path, text):
    strict = strict_projects()
    in_strict = [line for line in text.split("\n") if any(p in line.lower() for p in strict) and SENSITIVE_FILE.search(line)]
    return bool(in_strict or (any(p in str(path).lower() for p in strict) and SENSITIVE_STEP.search(text)))


def starts_new_review(brief):
    """True when the first round a brief names at its start is round 1, and not as "the fixes from round 1".
    Separate reviews were once counted together as two rounds, and the check then asked for the second reviewer for three days
    (2026-12-31). Without a clear label the old count goes on, which is the strict side."""
    m = re.search(r"(\b(?:from|since|after|in)\s+)?\bround\W*(\d+)", brief[:300], re.I)
    return bool(m) and m.group(2) == "1" and not m.group(1)


def is_human(e):
    """Only a message the user typed starts new work; background-task notices are also plain "user" rows."""
    if e["type"] != "user" or e.get("isMeta") or e.get("isCompactSummary") or any(b.get("type") == "tool_result" for b in blocks(e)):
        return False
    return (e.get("origin") or {}).get("kind", "human") == "human" and "<agent-message" not in json.dumps(e.get("message"))


def read(path, final=""):
    """Walk the transcript once and return what matters at the end, as a dict:
    change, review: positions of the last change and the last started review; text: what was changed; reviewer: its kind.
    verdict: APPROVED, CHANGES NEEDED, NONE (no verdict line), OTHER MODEL (another model answered), NO MODEL (no REVIEWER line),
             FALLBACK (approved, line for the user still missing), THIRD ROUND (approved, but the second reviewer was needed), FAILED (the run
             did not start or was stopped), or "" while it runs.
    need: The reviewer did not approve in two rounds, so only the second reviewer, the fallback or the user can close the review.
    told: position of the last accepted line to the user; everything up to there is explained.
    no, human: positions of the last "no" and of the user's last message.
    edits: [position, name, skipped] of every change since the last approved review started."""
    s = {"change": 0, "review": 0, "text": "", "reviewer": "", "verdict": "", "need": False, "told": 0, "no": 0, "human": 0, "edits": []}
    fails, paused, exit_line, last_cn, second_no = 0, False, False, 0, False
    new = set()  # start positions of new reviews: the first "no" of one starts the count again at 1
    calls, agents, starts, judged = {}, {}, {}, {}  # tool call -> kind, agent -> kind, agent -> start position, start -> verdict

    def reviewed(start):
        """The review that started here approved. An edit made after it is open again, also when a message came in between."""
        s["edits"] = [e for e in s["edits"] if e[0] > start]
        s["change"] = max([s["change"], *(e[0] for e in s["edits"] if not e[2])])

    def said(t, pos):
        nonlocal fails, paused, exit_line, second_no
        if FALLBACK_LINE.search(t) and s["verdict"] == "FALLBACK" and not is_sensitive(path, s["text"]):
            s["verdict"], s["need"], fails, second_no = "APPROVED", False, 0, False
            reviewed(s["review"])
        if EXIT_LINE.search(t) and not (s["need"] and SKIPPED.search(t) and not re.search("Not approved:", t, re.I)):
            s["told"], paused, exit_line = pos, bool(PAUSED.search(t)), True
            if not paused:
                s["edits"] = [[*e[:2], True] for e in s["edits"]]

    def answer(agent, t, pos):
        """Use the answer of one review. Reviews can overlap, so every "no" counts, and a "yes" from a review that started
        before the last "no" cannot close it."""
        nonlocal fails, paused, last_cn, second_no
        kind, start = agents[agent], starts[agent]
        v = verdict_of(t)
        if judged.get(start, "NONE") != "NONE":
            return  # the same answer can be in a transcript twice
        judged[start] = v
        if v != "NONE" and kind == "second-reviewer":
            model = MODEL.search(t)
            v = "NO MODEL" if not model else v if SECOND_ID in model.group(1).lower() else "OTHER MODEL"
        if v == CN:
            if kind == "reviewer" and start > last_cn:  # two separate reviews side by side are not two rounds
                fails = 1 if start in new else fails + 1
            second_no = second_no or kind != "reviewer"
            s["need"], s["verdict"], last_cn = s["need"] or fails >= 2 or second_no, CN, pos
            return
        if start < last_cn:
            return
        if v == "APPROVED" and kind == "fallback":
            v = "FALLBACK"
        elif v == "APPROVED" and kind == "reviewer" and s["need"]:
            v = "THIRD ROUND"
        elif v == "APPROVED":
            s["need"], fails, second_no = False, 0, False
            if kind == "second-reviewer" or not is_sensitive(path, s["text"]):
                reviewed(start)
            paused = paused and kind != "second-reviewer" and is_sensitive(path, s["text"])
        if start == s["review"]:
            s["verdict"] = v

    pos = 0
    for pos, line in enumerate(open(path, encoding="utf-8", errors="replace"), 1):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") not in ("user", "assistant", "attachment") or e.get("isSidechain"):
            continue
        if is_human(e):
            # A new message starts a new piece of work. An open review keeps its text, so a later fix still needs the same
            # kind of reviewer. After an accepted "Not approved:" the count starts clean, except after a pause.
            explained = exit_line and not paused and s["told"] > max(s["change"], s["review"])
            if explained:
                s.update(need=False, verdict="")
                fails, second_no = 0, False
            right = s["reviewer"] == "second-reviewer" or not is_sensitive(path, s["text"])
            approved = s["verdict"] == "APPROVED" and right and s["review"] > s["change"]
            if s["change"] and not (s["need"] or explained or approved):
                s["told"] = 0  # still open: ask again after this message
            else:  # the second reviewer is needed: the need itself stays, and asking more there caused false alarms
                s["change"], s["text"] = 0, s["text"] if s["verdict"] == CN or s["need"] or paused else ""
            exit_line, s["human"] = False, pos
        for b in blocks(e):
            if b.get("type") == "tool_use":
                name, args = b.get("name", ""), b.get("input") or {}
                kind = args.get("subagent_type") if name == "Agent" else agents.get(args.get("to")) if name == "SendMessage" else None
                if name == "Agent" and kind == "reviewer" and s["need"] and args.get("effort") == "{{BACKUP_EFFORT}}":
                    kind = "fallback"
                if kind in REVIEWERS or kind == "fallback":
                    calls[b.get("id")] = kind, pos
                    if name == "Agent" and starts_new_review(str(args.get("prompt") or "")):
                        new.add(pos)
                    if name == "SendMessage":
                        starts[args.get("to")] = pos
                    s.update(review=pos, reviewer=kind, verdict="")
                elif change_text(name, args):
                    plain = change_text(name, args)
                    ship = name in ("Bash", "PowerShell") and SHELL_BIG.search(plain) and not edits_file(str(args.get("command") or ""))
                    right = s["reviewer"] == "second-reviewer" or not SENSITIVE_STEP.search(plain)
                    if ship and right and s["verdict"] in ("APPROVED", "FALLBACK") and s["review"] > s["change"]:
                        continue  # committing or pushing exactly what was approved is not a new change
                    s.update(change=pos, text=(s["text"] + "\n" + plain)[-20000:])
                    s["edits"].append([pos, label(name, args, plain), False])
            elif b.get("type") == "tool_result" and b.get("tool_use_id") in calls:
                out = json.dumps(b.get("content"), ensure_ascii=False)
                m = re.search(r"agentId: (\w+)", out)
                if m:
                    agents[m.group(1)], starts[m.group(1)] = calls[b["tool_use_id"]]
                    if VERDICT.search(out):  # a reviewer that ran in the foreground answers right here
                        answer(m.group(1), out.replace("\\n", "\n"), pos)
                elif calls[b["tool_use_id"]][1] == s["review"] and (b.get("is_error") or "not found" in out or re.search(r'success\W+false', out)):
                    s["verdict"] = "FAILED"
            elif b.get("type") == "text" and e["type"] == "assistant":
                said(b.get("text", ""), pos)
            elif b.get("type") == "text":
                t = b.get("text", "")
                m = re.search(r'<agent-message from="(\w+)', t)
                if m and m.group(1) in agents:
                    answer(m.group(1), t, pos)
                for agent in ENDED.findall(t):
                    if agent in agents and starts[agent] == s["review"] and starts[agent] not in judged:
                        s["verdict"] = "FAILED"
    if final:
        said(final, pos + 1)
    s["no"] = last_cn
    return s


FALLBACK_HELP = (" If the second reviewer cannot run (error, weekly limit used up, or it would cost credits), start a NEW reviewer with effort {{BACKUP_EFFORT}} "
                 "and put this line in your final answer: \"Second reviewer could not run: <reason>. {{BACKUP}} {{BACKUP_EFFORT}} checked this instead.\"")


def problem(path, final=""):
    """Return (position, what is missing, whether the user was already told, whether the second reviewer is needed, and for a request that may not
    repeat: the last "no", the user's last message and whether something changed after it; then the user's last message and the changes nobody reviewed)."""
    s = read(path, final)
    change, review, verdict = s["change"], s["review"], s["verdict"]
    sensitive, at = is_sensitive(path, s["text"]), max(change, review)
    told, why = s["told"] >= at, ""
    if s["need"] and (change > review or verdict or s["reviewer"] == "reviewer"):
        if sensitive:
            why = ("This is database, login or security work in a strict project with an open review: only second-reviewer (effort {{SECOND_STRICT_EFFORT}}) can close it. "
                   "If the second reviewer cannot run, there is no fallback: end with \"Not approved: paused. Nothing is running. Next: you, <what the user must do so the second reviewer can run>\".")
        elif verdict == "FALLBACK" and change < review:
            why = "The fallback reviewer approved. Tell the user in your final answer, in its own line: \"Second reviewer could not run: <reason>. {{BACKUP}} {{BACKUP_EFFORT}} checked this instead.\""
        elif verdict == "FAILED" and change < review and s["reviewer"] == "second-reviewer":
            why = "The second review failed, so the second reviewer has not checked this." + FALLBACK_HELP
        elif verdict == "FAILED" and change < review and s["reviewer"] == "fallback":
            why = "The fallback run failed too, so nobody has checked the last fixes."
        elif verdict == "NONE" and change < review:
            why = "The last reviewer gave no \"VERDICT:\" line. Ask it for that line with SendMessage."
        elif verdict == "NO MODEL" and change < review:
            why = "second-reviewer did not name its model. Ask it for the \"REVIEWER:\" and \"VERDICT:\" lines with SendMessage."
        elif verdict == "OTHER MODEL" and change < review:
            why = "Another model answered as second-reviewer, so the second reviewer has not checked this." + FALLBACK_HELP
        else:
            why = ("The reviewer did not approve in two rounds, or the second reviewer asked for changes. If those answers were for the same review, run second-reviewer now "
                   "(effort {{SECOND_EFFORT}}) on the open problems and every fix since, even when everything looks fixed." + FALLBACK_HELP)
    elif change > review:
        need = "second-reviewer (effort {{SECOND_STRICT_EFFORT}})" if sensitive else "reviewer"
        why = f"You changed something and no review was started after it. Run {need} now on the finished change."
    elif change and sensitive and s["reviewer"] != "second-reviewer":
        why = "This is database, login or security work in a strict project: it needs second-reviewer (effort {{SECOND_STRICT_EFFORT}}), not reviewer."
    elif verdict == "FAILED" and change:
        why = ("The review run failed. " + ("Start second-reviewer again, or end with \"Not approved: paused. Nothing is running. Next: you, <what the user must do so the second reviewer can run>\"." if sensitive else "Start it again."))
    elif verdict == CN:
        why = "The last review said CHANGES NEEDED. Fix the real problems and review again, within the round limits."
    elif verdict in ("NONE", "NO MODEL"):
        why = "The last reviewer gave no \"VERDICT:\" line, or second-reviewer did not name its model in a \"REVIEWER:\" line. Ask it with SendMessage."
    elif verdict == "OTHER MODEL":
        why = ("Another model answered as second-reviewer. For database, login or security work in a strict project, end with \"Not approved: paused. Nothing is running. Next: you, <what the user must do so the second reviewer can run>\"; "
               "otherwise tell the user which model really checked it, or run reviewer.")
    once = (s["no"], s["human"], change > 0) if s["need"] and not sensitive else None
    return (at, why, told, s["need"], once, s["human"], named(s["edits"])) if why else (0, "", told, s["need"], None, 0, "")


def main():
    if (BASE / "REVIEW_GATE_OFF").exists():
        return
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    pos, why, told, need, once, human, names = problem(data["transcript_path"], data.get("last_assistant_message") or "")
    if not why:
        return
    sid = re.sub(r"[^\w-]", "", str(data.get("session_id") or "unknown"))
    f = STATE / sid
    seen = f.read_text().split() if f.exists() else []
    key = str(pos) if need or not names else f"{pos}/{human}"  # for an open edit, a new message starts the count again
    if once:
        key = f"{once[0]}/{zlib.crc32(why.encode())}/{once[1]}"  # the same request, for the same "no", after the same message
        if seen and seen[0] != key and seen[0].rsplit("/", 1)[0] == key.rsplit("/", 1)[0]:
            seen = [key, "1" if once[2] else "3"]  # a new message from the user: once more, and only if something changed
    count = int(seen[1]) if len(seen) == 2 and seen[0] == key else 0
    # While the second reviewer is needed, a line to the user is enough only after this check has asked once.
    if count > 2 or (count == 2 and not (names or need)) or (told and (count or not need)):
        return
    STATE.mkdir(parents=True, exist_ok=True)
    if count == 2:  # two asks were ignored: show it once, instead of going quiet
        f.write_text(f"{key} 3")
        return print(json.dumps({"systemMessage": f"[review gate]{names} " + (
            "The second reviewer still has to check this." if need else "I will ask again after your next message.")}))
    last = " This is the last time I ask before the next message. If it still gets no review, end with a line \"Not reviewed yet: <the files>\"." if count and names and not need else ""
    f.write_text(f"{key} {count + 1}")
    print(json.dumps({"decision": "block", "reason": (
        f"[review gate] {why}{names}{last} The rule is in ~/.claude/rules/skill-router.md. " + (
            "\"Review skipped:\" does not count here. If the second reviewer and the fallback used their 3 rounds together, neither can run, the work is "
            "paused, or the user skipped the second reviewer, end with \"Not approved: <open problem>\", \"Not approved: paused. <what is running, or Nothing is running>. Next: <you or me>, <what>\" or "
            "\"Not approved: the user skipped the second reviewer: '<their exact words>'\", and name the fixes nobody checked." if need else
            "If this change truly needs no review (small, or the work is still unfinished), end with a line \"Review skipped: <reason>\". "
            "If the work waits on something, end with \"Not approved: paused. <what is running, or Nothing is running>. Next: <you or me>, <what>\".")
        + " The user reads that line, so be honest and plain.")}))


if __name__ == "__main__":
    try:
        main()
    except Exception as err:  # a broken gate must not trap a session, but it must not be silent either
        print(json.dumps({"systemMessage": f"Review gate could not run: {type(err).__name__}: {err}"}))
    sys.exit(0)
