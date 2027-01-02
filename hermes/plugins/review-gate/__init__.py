"""Review gate: no finished turn with edited files and no review.

Why: the Reviewer rule in SOUL.md is text and can be forgotten. post_tool_call notes the order of file edits and review runs
and reads finished result files; pre_verify fires just before Hermes finishes a turn that edited files and sends it back if
the review is missing, said no, or needs the second reviewer. When the reviewer did not approve in two rounds, only the second reviewer, the fallback or the user
can close it: the worker once closed such a review itself and missed a real problem.
Ways out, visible to the user: "Review skipped: <reason>" (not while the second reviewer is needed) or "Not approved: <problem>".
An edit stays open until the right review of it ran or the user was told why not (2026-12-31): Hermes calls pre_verify only in turns
with write_file or patch edits, so pre_llm_call reminds the next turn, and transform_llm_output reads the answer and adds what is
not reviewed. Open work is kept in a file, so a restart does not lose it.
Limits: it sees only write_file and patch edits, and it asks at most twice per turn. It proves what the result file says, not that the answer was right.
"""
import json
import os
import pathlib
import re
import time

CONFIG = pathlib.Path.home() / ".ai-workbench" / "config.json"  # written by setup.py: models and strict projects
LEVELS = ["low", "medium", "high", "xhigh", "max", "ultra"]
EDIT_TOOLS = {"write_file", "patch"}
# Briefs, results and scratch files. var/folders is where a Mac keeps its temporary files.
IGNORED = re.compile(r"[\\/](memories|temp|tmp|var[\\/]folders)[\\/]", re.I)
# Database, login and security work in a strict project needs the second reviewer.
SENSITIVE = re.compile(r"supabase[\\/]migrations|[\\/][\w-]*(auth|login|security|rls)[^\\/]*", re.I)
RUN = re.compile(r"\bhermes(?:\.exe)?\b.*\bchat\b(?=.*(?:-m|--model)[ =](\S+))(?=.*--reasoning[ =](\w+))(?!.*--help\b)", re.S)
RESULT = re.compile(r"(?<![0-9&])>\s*(?:\"([^\"]+)\"|'([^']+)'|([^\s&|;]+))")
BRIEF = re.compile(r"--query-file[ =](?:\"([^\"]+)\"|'([^']+)'|([^\s&|;]+))")
REASONING = re.compile(r"--reasoning[ =]\w+")
CD = re.compile(r"\bcd\s+(?:\"([^\"]+)\"|'([^']+)'|([^\s&|;]+))")
VERDICT = re.compile(r"VERDICT:\W*(\w+(?: \w+)?)", re.I)
MODEL = re.compile(r"REVIEWER:\s*`?([\w.-]+)")
SKIPPED = re.compile(r"^\W*Review skipped:\W*\S", re.I | re.M)
NOT_APPROVED = re.compile(r"^\W*Not approved:\W*\S", re.I | re.M)
PAUSED = re.compile(r"^\W*Not approved:\W*paused\b", re.I | re.M)
FALLBACK_LINE = re.compile(r"^\W*Second reviewer could not run:\W*\S", re.I | re.M)
_state: dict = {}  # session_id -> what happened so far
STATE = pathlib.Path(__file__).resolve().parents[2] / "review-gate-state"  # one small file per session with open work


def config():
    try:
        return json.loads(CONFIG.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def review_kind(command, need):
    """Return "second", "fallback", "reviewer" or "" for a terminal command, using the models chosen in setup."""
    m, models = RUN.search(command), config().get("hermes_models") or {}
    if not m or not models:
        return ""
    model, effort = m.group(1).strip("\"'"), m.group(2).lower()
    level = LEVELS.index(effort) if effort in LEVELS else -1
    # Second first: without access to a second model, both jobs use one model and only the effort differs.
    for kind, job in (("second", "second"), *([("fallback", "backup")] if need else []), ("reviewer", "reviewer")):
        if job in models and model == models[job]["id"] and level >= LEVELS.index(models[job]["effort"]):
            return kind
    return ""


def is_sensitive(path):
    return any(p and p.lower() in path.lower() for p in config().get("strict_projects") or []) and bool(SENSITIVE.search(path))


def fresh():
    # last: "edit" or the kind of the last review. fails: reviewer answers that asked for changes. quiet: the user was told, nothing new since.
    return {"last": "", "fails": 0, "need": False, "verdict": "", "sensitive": False, "quiet": False,
            "waiting": [], "new": [], "last_path": "", "step": 0, "last_no": 0, "second_no": False,
            "edits": [], "asks": 0}  # edits: [step, path, skipped] of every edit since the last approved review started


def recall(session_id):
    """What happened so far in this session, also after a restart."""
    if session_id not in _state:
        try:
            _state[session_id] = fresh() | json.loads(state_file(session_id).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            _state[session_id] = fresh()
    return _state[session_id]


def state_file(session_id):
    return STATE / (re.sub(r"[^\w-]", "", str(session_id) or "none") + ".json")


def keep(session_id):
    """Save open work. Without a file the check still works, only a restart would lose it."""
    s = _state[session_id]
    try:
        if s["edits"] or s["need"] or s["fails"]:
            STATE.mkdir(parents=True, exist_ok=True)
            state_file(session_id).write_text(json.dumps(s), encoding="utf-8")
        else:
            state_file(session_id).unlink(missing_ok=True)
    except OSError:
        pass


def named(edits):
    """The edits no review has covered, as one sentence."""
    paths = list(dict.fromkeys(e[1] for e in edits if not e[2]))
    skipped = [p for p in dict.fromkeys(e[1] for e in edits if e[2]) if p not in paths]
    short = lambda x, n: ", ".join(x[-n:]) + (f" and {len(x) - n} more" if len(x) > n else "")
    return (f" Not reviewed yet: {short(paths, 8)}." if paths else "") + (
        f" Skipped earlier, tell the reviewer about these too: {short(skipped, 5)}." if paths and skipped else "")


def first(match):
    return next((g for g in match.groups() if g), "") if match else ""


def result_file(command, workdir):
    """Full path of the file the review writes to, or "" when there is none or it cannot be known (a shell variable)."""
    # Only what comes after the review command: the brief may be written with ">" in the same line.
    path = first(RESULT.search(command, REASONING.search(command).end()))
    if not path:
        return ""
    base = first(CD.search(command)) or workdir or ""
    if "$" in path + (first(CD.search(command)) if not re.match(r"[\\/]|[A-Za-z]:", path) else ""):
        return ""
    path = path if re.match(r"[\\/]|[A-Za-z]:", path) else f"{base}/{path}"
    return re.sub(r"^/([A-Za-z])/", r"\1:/", path) if os.name == "nt" else path


def starts_new_review(brief):
    """True when the first round a brief names at its start is round 1, and not as "the fixes from round 1".
    Separate reviews were once counted together as two rounds, and the check then asked for the second reviewer for three days
    (2026-12-31). Without a clear label the old count goes on, which is the strict side."""
    m = re.search(r"(\b(?:from|since|after|in)\s+)?\bround\W*(\d+)", brief[:300], re.I)
    return bool(m) and m.group(2) == "1" and not m.group(1)


def brief_text(command, workdir):
    """The start of the brief file of a review, or "" when it cannot be read."""
    path = first(BRIEF.search(command))
    if path and not re.match(r"[\\/]|[A-Za-z]:", path):
        path = f"{first(CD.search(command)) or workdir or ''}/{path}"
    try:
        with open(re.sub(r"^/([A-Za-z])/", r"\1:/", path), encoding="utf-8", errors="replace") as f:
            return f.read(300)
    except OSError:
        return ""


def verdict_of(text):
    """The last "VERDICT:" in an answer. Anything but a clear approval, such as "VERDICT: Fixes", means changes are needed."""
    found = VERDICT.findall(text)
    return "NONE" if not found else "APPROVED" if found[-1].lower().startswith("approved") else "CHANGES NEEDED"


def judge(s, kind, text, start):
    """Use one answer. Reviews can overlap: every "no" counts, and a "yes" from a run started before the last "no" cannot close it."""
    v = verdict_of(text)
    if v != "NONE" and kind == "second":
        model = MODEL.search(text)
        v = "NO MODEL" if not model else v if (config().get("hermes_models") or {}).get("second", {}).get("id", "") in model.group(1).lower() else "OTHER MODEL"
    if v == "CHANGES NEEDED":
        if kind == "reviewer" and start > s["last_no"]:  # two separate reviews side by side are not two rounds
            s["fails"] = 1 if start in s["new"] else s["fails"] + 1
        s["second_no"] = s["second_no"] or kind != "reviewer"
        s["step"] += 1
        s.update(need=s["need"] or s["fails"] >= 2 or s["second_no"], last_no=s["step"])
        if s["last"] != "edit":
            s["verdict"] = v
        return
    if start < s["last_no"]:
        return
    if v == "APPROVED" and kind == "fallback":
        v = "FALLBACK"
    elif v == "APPROVED" and not (kind == "reviewer" and s["need"]):
        s.update(fails=0, need=False, second_no=False)
        s["sensitive"] = s["sensitive"] and kind != "second"
        if not s["sensitive"]:
            s["edits"] = [e for e in s["edits"] if e[0] >= start]
    if s["last"] == kind:
        s["verdict"] = v


def collect(s, ending=False):
    """Read the reviews that finished. A run ends its output with a session_id line. ending: the turn is about to finish."""
    left = []
    for kind, path, start in s["waiting"]:
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                text = f.read()
            quiet = text.strip() and time.time() - os.path.getmtime(path) > 60  # wrote something, then nothing more: it stopped
        except OSError:
            text, quiet = "", False
            if ending:  # the shell makes the file when the run starts, so no file means no run
                if s["last"] == kind and path == s["last_path"]:
                    s["verdict"] = "NO FILE"
                continue
        if VERDICT.search(text) or "session_id:" in text:
            judge(s, kind, text, start)
            continue
        if quiet and ending and s["last"] == kind and path == s["last_path"]:
            s["verdict"] = "NONE"  # probably stopped; the real answer still counts if it comes
        left.append((kind, path, start))
    s["waiting"] = left


def note(tool_name="", args=None, session_id="", status="", result=None, **_):
    args = args if isinstance(args, dict) else {}
    s = recall(session_id)
    command = str(args.get("command") or "") if tool_name == "terminal" else ""
    kind = review_kind(command, s["need"])
    # The next round may use the same file name, so an older answer is read before the new run is noted.
    if not kind or result_file(command, args.get("workdir")) not in [w[1] for w in s["waiting"]]:
        collect(s)
        kind = review_kind(command, s["need"])
    if tool_name in EDIT_TOOLS and status not in ("error", "blocked"):
        path = str(args.get("path") or args.get("file_path") or "")
        s["sensitive"] = s["sensitive"] or is_sensitive(path)
        if not IGNORED.search(path) or s["need"]:  # with an open review every edit counts: mockups live in "work" folders too
            s.update(last="edit", verdict="", quiet=False)
            s["edits"].append([s["step"], path, False])
            keep(session_id)
    elif kind:
        path = result_file(command, args.get("workdir"))
        s["waiting"] = [w for w in s["waiting"] if w[1] != path] + ([(kind, path, s["step"] + 1)] if path else [])
        s["step"] += 1
        if starts_new_review(brief_text(command, args.get("workdir"))):
            s["new"].append(s["step"])  # its first "no" starts the count again at 1
        s.update(last=kind, last_path=path, verdict="", quiet=False)
        if not path:  # nothing to read later; a run in the foreground shows its answer right here
            if VERDICT.search(str(result or "")):
                judge(s, kind, str(result).replace("\\n", "\n"), s["step"])
            else:
                s["verdict"] = "NO FILE"
        keep(session_id)


FALLBACK_HELP = (" If the second reviewer cannot run (error, limit used up, or \"Extra usage\" went up), run a new review with the backup model from SOUL.md instead and put this line in your "
                 "final answer: \"Second reviewer could not run: <reason>. <backup model> checked this instead.\"")


NO_FILE = ("This check cannot find the result of the last review. Write it to a file with a full path, without shell variables, as SOUL.md says, "
           "and run the review again.")


def missing(s, sensitive, paths):
    """What still has to happen, or "" when the turn may end."""
    v, last = s["verdict"], s["last"]
    if s["need"]:
        if last in ("second", "fallback") and not v:
            return ""  # still running
        if sensitive:
            return ("This is database, login or security work in a strict project with an open review: only the second reviewer at xhigh can close it, there is no fallback. "
                    "If the second reviewer cannot run, end with \"Not approved: paused. Nothing is running. Next: you, <what the user must do so the second reviewer can run>\".")
        if v == "FALLBACK":
            return "The fallback reviewer approved. Tell the user in its own line: \"Second reviewer could not run: <reason>. <backup model> checked this instead.\""
        if v == "OTHER MODEL":
            return "Another model answered instead of the second reviewer, so the second reviewer has not checked this." + FALLBACK_HELP
        if v == "NO FILE":
            return NO_FILE + (FALLBACK_HELP if last == "second" else "")
        if v in ("NONE", "NO MODEL"):
            return ("The last result file has no \"VERDICT:\" line, or no \"REVIEWER:\" line with the model. Run that review again and ask for both lines."
                    + (FALLBACK_HELP if last == "second" else ""))
        return ("The reviewer did not approve in two rounds, or the second reviewer asked for changes. If those answers were for the same review: Run the second reviewer now with the exact command in "
                "SOUL.md, on the open problems and every fix since, even when everything looks fixed." + FALLBACK_HELP)
    if not paths:
        return ""
    if v == "CHANGES NEEDED":
        return "The last review said CHANGES NEEDED. Fix the real problems and review again, within the round limits."
    if v == "NO FILE":
        return NO_FILE
    if v in ("NONE", "NO MODEL"):
        return "The last result file has no \"VERDICT:\" line, or no \"REVIEWER:\" line with the model. Run that review again and ask for both lines."
    if v == "OTHER MODEL":
        return "Another model answered instead of the second reviewer. Tell the user, and for database, login or security work in a strict project end with \"Not approved: paused. Nothing is running. Next: you, <what the user must do so the second reviewer can run>\"."
    if last == "second" or (last in ("reviewer", "fallback") and not sensitive):
        return ""
    return ("You edited files and the right review was not started after the last edit. Run it now with the exact command in the Reviewer section of SOUL.md "
            "(database, login or security work in a strict project: the second reviewer, its strict effort).")


def gate(session_id="", attempt=0, final_response="", changed_paths=None, **_):
    s = recall(session_id)
    collect(s, ending=True)
    paths, final = [str(p) for p in changed_paths or [] if not IGNORED.search(str(p))], final_response or ""
    sensitive = s["sensitive"] or any(is_sensitive(p) for p in paths)
    if s["verdict"] == "FALLBACK" and FALLBACK_LINE.search(final) and not sensitive:
        s.update(verdict="APPROVED", need=False, fails=0, second_no=False, edits=[])
    why = missing(s, sensitive, paths)
    if attempt >= 2 or not why or s["quiet"]:
        return None
    # While the second reviewer is needed, a line to the user is enough only after this check has asked once.
    if (SKIPPED.search(final) and not s["need"]) or (NOT_APPROVED.search(final) and (attempt or not s["need"])):
        told(s, final)
        if NOT_APPROVED.search(final) and not PAUSED.search(final):
            s.update(fresh(), edits=s["edits"])  # the next work starts clean; a pause keeps the count
        keep(session_id)
        return None
    s["asks"] = attempt + 1
    return {"action": "continue", "message": f"[review gate] {why}{named(s['edits'])} " + (
        "\"Review skipped:\" does not count here. If the second reviewer and the fallback used their 3 rounds together, neither can run, the work is paused, or the user skipped "
        "the second reviewer, end with \"Not approved: <open problem>\", \"Not approved: paused. <what is running, or Nothing is running>. Next: <you or me>, <what>\" or \"Not approved: the user skipped the second reviewer: '<their exact words>'\", "
        "and name the fixes nobody checked." if s["need"] else
        "If this truly needs no review (small, or unfinished), end with a line \"Review skipped: <reason>\". If the work waits on something, end with "
        "\"Not approved: paused. <what is running, or Nothing is running>. Next: <you or me>, <what>\".")}


def told(s, final):
    """The user was told: quiet for now. Only a pause keeps the edits open."""
    s["quiet"] = True
    if not PAUSED.search(final):
        s["edits"] = [[*e[:2], True] for e in s["edits"]]


def still_open(s):
    collect(s, ending=True)
    paths = [e[1] for e in s["edits"] if not e[2]]
    return missing(s, s["sensitive"], paths) if paths else ""


def remind(session_id="", **_):
    """A new message: what is still open comes back, also in a turn without edits. While the second reviewer is needed nothing is added,
    because asking more there caused false alarms; the need itself stays."""
    s = recall(session_id)
    why = still_open(s)
    s["asks"] = 0
    if s["need"] or not why:
        return None
    s["quiet"] = False
    return {"context": f"[review gate] Still open from before this message: {why}{named(s['edits'])} First do what the user asks now, then this. If it truly needs no review, "
                       "end with a line \"Review skipped: <reason>\"; if it waits on something, with \"Not approved: paused. <what is running, or Nothing is running>. Next: <you or me>, <what>\"."}


def show(response_text="", session_id="", **_):
    """The final answer: read what the user was told, and add the edits that are still not reviewed."""
    s = recall(session_id)
    why = still_open(s)
    if not s["need"] and (SKIPPED.search(response_text) or NOT_APPROVED.search(response_text)):
        told(s, response_text)
    keep(session_id)
    if not why or s["quiet"] or NOT_APPROVED.search(response_text) or (s["need"] and s["asks"] < 2):
        return None
    return f"{response_text}\n\n{named(s['edits']).strip()}" + (" The second reviewer still has to check this." if s["need"] else "")


def register(ctx):
    ctx.register_hook("pre_llm_call", remind)
    ctx.register_hook("transform_llm_output", show)
    ctx.register_hook("post_tool_call", note)
    ctx.register_hook("pre_verify", gate)
