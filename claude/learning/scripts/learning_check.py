"""Stop hook: every N replies, ask Claude to review the recent turns and save what it learned.

Why: this is the Claude version of Hermes' background review ("should any memory or skill be saved or
updated?" every ~10 turns). A Stop hook that returns decision "block" makes Claude continue in the same
session with the reason as its next instruction (documented in code.claude.com/docs/en/hooks).

Loop safety: when Claude is already continuing because of a Stop hook, stop_hook_active is true and this
script does nothing, so the check can never chain. Claude Code also caps consecutive continuations.

Off switch: create ~/.claude/learning/PAUSED (or set learning_check_enabled false in config.json).
"""
import json
import pathlib
import sys
import time

BASE = pathlib.Path.home() / ".claude" / "learning"
STATE = BASE / "state" / "sessions"


def load_cfg() -> dict:
    try:
        return json.loads((BASE / "config.json").read_text(encoding="utf-8"))
    except Exception:
        return {}


def prune_old_state(days: int = 14) -> None:
    # Session counters are tiny; drop ones untouched for two weeks so the folder never grows forever.
    cutoff = time.time() - days * 86400
    for f in STATE.glob("*.json"):
        try:
            if f.stat().st_mtime < cutoff:
                f.unlink()
        except Exception:
            pass


def main() -> None:
    if (BASE / "PAUSED").exists():
        return
    cfg = load_cfg()
    if not cfg.get("learning_check_enabled", True):
        return
    every = int(cfg.get("learning_check_every_n_replies", 10) or 10)
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    if data.get("stop_hook_active"):
        return  # we are inside a continuation already; never chain
    sid = "".join(c for c in str(data.get("session_id") or "unknown") if c.isalnum() or c in "-_")[:80]
    STATE.mkdir(parents=True, exist_ok=True)
    f = STATE / f"{sid}.json"
    try:
        n = json.loads(f.read_text(encoding="utf-8")).get("replies", 0)
    except Exception:
        n = 0
    n += 1
    f.write_text(json.dumps({"replies": n}), encoding="utf-8")
    if n % 50 == 1:
        prune_old_state()
    if n % every != 0:
        return
    reason = (
        f"[learning check, automatic every {every} replies] Before ending, take one short step: look back "
        f"over the last ~{every} turns of this session.\n"
        "1. Durable corrections, preferences or facts about the user, their work or projects that are not "
        "already in memory or CLAUDE.md: save or update a memory (one fact per file, check for duplicates "
        "first, never store secrets, tokens or private data).\n"
        "2. A skill or agent that gave wrong or outdated guidance, or a multi-step workflow that repeated "
        "2+ times: add one bullet under a '## Gotchas' heading at the end of that skill or agent file "
        "(create the heading if missing): what went wrong and what to do instead (no backup needed; the "
        "changelog line is the record); if the change is bigger than a few lines, add it to "
        "~/.claude/learning/proposals.md instead.\n"
        "3. Log each change as one line in ~/.claude/learning/changelog.md (date, file, what, why).\n"
        "Then reply with exactly one short line starting with 'Learned:' naming what you saved, or end "
        "without any message if nothing qualified. Do not continue or redo the user's task."
    )
    print(json.dumps({"decision": "block", "reason": reason}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass  # a learning helper must never break a session
    sys.exit(0)
