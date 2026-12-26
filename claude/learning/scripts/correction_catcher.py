"""UserPromptSubmit hook: notice corrections and lasting preferences in the user's message.

Why: corrections are the most valuable lessons (Hermes and ECC both treat "user corrections" as
the main learning signal). This costs no model call: a regex looks for correction or preference
phrasing and, on a hit, adds one short note to Claude's context asking it to
save a memory if the lesson is durable. It never blocks the prompt and never stores the prompt text.

It also hands each session the current reviewer rule (see reviewer_rule below); that part ignores the off switch.

Off switch: create ~/.claude/learning/PAUSED (or set correction_catcher_enabled false in config.json).
"""
import hashlib
import json
import pathlib
import re
import sys
from datetime import datetime, timezone

BASE = pathlib.Path.home() / ".claude" / "learning"

# Phrases that usually mean "you got it wrong" or "remember this for next time".
# Kept fairly specific so ordinary requests don't trigger it; a false hit only adds one line of context.
PATTERNS = [
    r"^\s*(no|nope|wrong)\b[\s,.!]",
    r"\bi (already )?(told|said|asked) (you)\b",
    r"\bas i (said|mentioned)\b",
    r"\b(stop|quit) (doing|using|adding)\b",
    r"\b(don'?t|do not|never) (do|use|add|put|write|say|call|make) (that|this|it)\b",
    r"\bthat'?s (wrong|incorrect|not (right|what i))\b",
    r"\bnot what i (asked|wanted|meant|said)\b",
    r"\byou (forgot|missed|ignored|skipped)\b",
    r"\b(from now on|going forward|next time|every time|always remember)\b",
    r"\bremember (that|to|this)\b",
    r"\bi (prefer|want you to always|don'?t like)\b",
    r"\bagain\?",
]
RX = re.compile("|".join(PATTERNS), re.IGNORECASE)

NOTE = (
    "[learning] This message may contain a correction or a lasting preference. Handle the request "
    "first. Then, if the lesson will matter in future sessions (not a one-off), save or update a "
    "memory following the memory rules (check for an existing one first; never store secrets) and "
    "mention it in one short line. If it is one-off, ignore this note."
)


def reviewer_rule(session_id: str) -> str:
    """Return the current reviewer rule once per session, and again whenever the rule changes.

    Why: rule and agent files may not reload in a chat that is already open, and the rule must
    apply in new and existing sessions. The text is read from skill-router.md, so there
    is only one copy to edit. Nothing is returned if the session already has this version.
    """
    text = (pathlib.Path.home() / ".claude" / "rules" / "skill-router.md").read_text(encoding="utf-8")
    start = text.find("Reviewer and advisor (")
    if start < 0 or not re.fullmatch(r"[\w-]+", session_id):
        return ""
    rule = text[start:].strip()
    digest = hashlib.sha256(rule.encode("utf-8")).hexdigest()
    seen = BASE / "state" / "reviewer-rule" / session_id
    if seen.exists() and seen.read_text(encoding="utf-8") == digest:
        return ""
    seen.parent.mkdir(parents=True, exist_ok=True)
    seen.write_text(digest, encoding="utf-8")
    return ("[reviewer rule] Current version of the user's saved rule in ~/.claude/rules/skill-router.md. "
            "It replaces any older copy in this session; no need to mention it.\n\n" + rule)


def correction_note(data: dict) -> str:
    if (BASE / "PAUSED").exists():
        return ""
    try:
        cfg = json.loads((BASE / "config.json").read_text(encoding="utf-8"))
        if not cfg.get("correction_catcher_enabled", True):
            return ""
    except Exception:
        pass
    prompt = (data.get("prompt") or "")[:4000]
    if not prompt or not RX.search(prompt):
        return ""
    # Count hits only (no prompt text) so the weekly curator can see how often corrections happen.
    try:
        stats = BASE / "state" / "correction-hits.log"
        stats.parent.mkdir(parents=True, exist_ok=True)
        with stats.open("a", encoding="utf-8") as f:
            f.write(f"{datetime.now(timezone.utc).isoformat()}\t{data.get('session_id', '')}\n")
    except Exception:
        pass
    return NOTE


def main() -> None:
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    except Exception:
        return
    parts = []
    # Separate try blocks: a problem in one helper must not silence the other.
    for helper in (lambda: reviewer_rule(str(data.get("session_id") or "")), lambda: correction_note(data)):
        try:
            parts.append(helper())
        except Exception:
            pass
    context = "\n\n".join(p for p in parts if p)
    if context:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": context}}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass  # a learning helper must never break a prompt
    sys.exit(0)
