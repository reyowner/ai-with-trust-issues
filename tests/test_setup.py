"""Runs setup.py into temporary folders for every kind of subscription and tests what it installed.

Run: python tests/test_setup.py    It does not touch your real files and downloads nothing.
"""
import importlib.util
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
bad = count = 0


def check(name, ok):
    global bad, count
    count += 1
    bad += not ok
    print("ok  " if ok else "FAIL", name)


def hermes_dir(home):
    return home / "AppData" / "Local" / "hermes" if sys.platform == "win32" else home / ".hermes"


def setup(home, *args, stdin="", root=ROOT):
    # HOME is the user folder on Mac and Linux, USERPROFILE on Windows. Without both, the test would change your real files.
    env = {**{k: v for k, v in os.environ.items() if k != "HERMES_HOME"}, "HOME": str(home), "USERPROFILE": str(home), "LOCALAPPDATA": str(home / "AppData" / "Local"), "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    r = subprocess.run([sys.executable, str(root / "setup.py"), *args], env=env, input=stdin, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        print(r.stdout[-800:], r.stderr[-800:])
    outside = [l for l in r.stdout.split("\n") if re.match(r"(written|same|kept|skipped) ", l) and str(home) not in l]
    if outside:
        raise SystemExit("STOP, setup touched something outside the test folder: " + outside[0])
    return r, env


def new_home(tmp, name, hermes=True):
    home = pathlib.Path(tmp) / name / "Test Person"
    hermes_dir(home).mkdir(parents=True)
    if hermes:
        (hermes_dir(home) / "config.yaml").write_text("a: 1\n", encoding="utf-8")
    return home


def hook(home, env, session, event, cwd="C:/code/app", **extra):
    data = {"session_id": session, "hook_event_name": event, "cwd": cwd, **extra}
    script = home / ".ai-workbench" / "codex" / "review_check.py"
    r = subprocess.run([sys.executable, str(script)], env=env, input=json.dumps(data), capture_output=True, text=True, encoding="utf-8")
    if event in ("Stop", "SubagentStop") and not r.stdout.strip():
        raise SystemExit("Codex expects JSON after " + event)
    return json.loads(r.stdout) if r.stdout.strip() else {}


def patch(path):
    return {"tool_name": "apply_patch", "tool_input": {"command": f"*** Begin Patch\n*** Update File: {path}\n+x\n*** End Patch"}}


with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    want = {("claude", "yes"): ("claude-opus-5-6", "claude-fable-5-2", "high"), ("claude", "no"): ("claude-opus-5-6", "claude-opus-5-6", "xhigh"),
            ("chatgpt", "yes"): ("gpt-6.2-sol", "gpt-6.3-astra", "high"), ("chatgpt", "no"): ("gpt-6.2-sol", "gpt-6.2-sol", "xhigh")}
    for (sub, second), (first_id, second_id, effort) in want.items():
        name = f"{sub}, second model {second}"
        home = new_home(tmp, name.replace(", ", "-").replace(" ", "-"))
        r, env = setup(home, "--yes", "--models", sub, "--second", second)
        check(f"{name}: setup runs", r.returncode == 0)
        cfg = json.loads((home / ".ai-workbench" / "config.json").read_text(encoding="utf-8"))
        check(f"{name}: right models saved", (cfg["hermes_models"]["reviewer"]["id"], cfg["hermes_models"]["second"]["id"], cfg["hermes_models"]["second"]["effort"]) == (first_id, second_id, effort))
        if sub == "claude":
            text = (home / ".claude" / "agents" / "second-reviewer.md").read_text(encoding="utf-8")
            check(f"{name}: agent file", f"model: {second_id}\neffort: {effort}\n" in text and not (home / ".codex").exists())
        else:
            t = tomllib.loads((home / ".codex" / "agents" / "second-reviewer.toml").read_text(encoding="utf-8"))
            check(f"{name}: agent file", (t["model"], t["model_reasoning_effort"]) == (second_id, effort) and not (home / ".claude").exists())
            t = tomllib.loads((home / ".codex" / "agents" / "strict-reviewer.toml").read_text(encoding="utf-8"))
            said_by = {n: tomllib.loads((home / ".codex" / "agents" / f"{n}.toml").read_text(encoding="utf-8"))["description"] for n in ("reviewer", "second-reviewer", "strict-reviewer")}
            check(f"{name}: every Codex reviewer points strict work to strict-reviewer", all("strict-reviewer" in said_by[n] for n in ("reviewer", "second-reviewer")) and "use second-reviewer" not in str(said_by) and "from the first round" in said_by["strict-reviewer"])
            check(f"{name}: strict reviewer has its own effort", (t["model"], t["model_reasoning_effort"]) == (second_id, "xhigh"))
        rules = "".join(p.read_text(encoding="utf-8") for p in home.rglob("*") if p.is_file() and p.suffix in (".md", ".toml"))
        other = ("GPT-6", "gpt-6") if sub == "claude" else ("Opus", "Fable", "claude-opus", "claude-fable")
        check(f"{name}: no models of the other company, nothing left unfilled", not any(o in rules for o in other) and "{{" not in rules)
        spec = importlib.util.spec_from_file_location("plug", hermes_dir(home) / "plugins" / "review-gate" / "__init__.py")
        plug = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(plug)
        plug.CONFIG = home / ".ai-workbench" / "config.json"
        run = lambda m, e: plug.review_kind(need=False, command=f"hermes chat --oneshot -Q --query-file b.md -m {m} --provider {cfg['hermes_models'] and 'x'} --reasoning {e} > r.md 2>&1")
        check(f"{name}: Hermes check knows both reviewers", (run(first_id, "high"), run(second_id, effort), run(first_id, "medium"), run("some-other-model", "high")) == ("reviewer", "second", "", ""))
        own = sorted(p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md"))
        places = [hermes_dir(home) / "skills" / "productivity", home / (".claude" if sub == "claude" else ".agents") / "skills"]
        check(f"{name}: all {len(own)} own skills in both tools", len(own) == 5 and all((p / s / "SKILL.md").exists() for p in places for s in own))
        again, _ = setup(home, "--yes")
        check(f"{name}: second run changes nothing", "written" not in again.stdout.replace("written   " + str(home / ".ai-workbench" / "config.json"), ""))

    copy = pathlib.Path(tmp) / "opened-in-finder"
    shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    for folder in ("claude", "claude/agents", "hermes/plugins/review-gate"):
        (copy / folder / ".DS_Store").write_bytes(b"\x00\x00\x00\x01Bud1\x80\xff")
    home = new_home(tmp, "finder")
    r, _ = setup(home, "--yes", "--models", "claude", "--second", "yes", root=copy)
    check("hidden files a Mac leaves in folders are ignored", r.returncode == 0 and not list(home.rglob(".DS_Store")))

    home = new_home(tmp, "switch", hermes=False)
    (home / ".codex").mkdir()
    (home / ".codex" / "AGENTS.md").write_text("My own rule.\n", encoding="utf-8")
    (home / ".codex" / "hooks.json").write_text(json.dumps({"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "python mine.py"}]}]}}), encoding="utf-8")
    r, env = setup(home, stdin="\nn\ny\ny\n")
    cfg_file = home / ".ai-workbench" / "config.json"
    cfg = json.loads(cfg_file.read_text(encoding="utf-8"))
    check("questions: finds Codex and suggests ChatGPT", cfg["subscriptions"] == ["chatgpt"] and cfg["second_access"] == {"chatgpt": False})
    check("your own rules and hooks stay", "My own rule." in (home / ".codex" / "AGENTS.md").read_text(encoding="utf-8") and "mine.py" in (home / ".codex" / "hooks.json").read_text(encoding="utf-8"))
    cfg["strict_projects"] = ["strict-app"]
    cfg_file.write_text(json.dumps(cfg), encoding="utf-8")
    setup(home, "--yes", "--models", "both", "--second", "yes")
    cfg = json.loads(cfg_file.read_text(encoding="utf-8"))
    check("switching to both keeps strict projects", cfg["strict_projects"] == ["strict-app"] and (home / ".claude" / "CLAUDE.md").exists())
    hooks = json.loads((home / ".codex" / "hooks.json").read_text(encoding="utf-8"))["hooks"]["Stop"]
    check("Codex hook is added only once", json.dumps(hooks).count("review_check.py") == 1)

    start = subprocess.run(hooks[-1]["hooks"][0]["command"], shell=True, env=env, input=json.dumps({"session_id": "z", "hook_event_name": "Stop", "cwd": "/x"}), capture_output=True, text=True, encoding="utf-8")
    check("Codex can start the saved command on this system", start.returncode == 0 and start.stdout.strip().startswith("{"))
    saved = json.loads((home / ".claude" / "settings.json").read_text(encoding="utf-8"))["hooks"]
    runs = [subprocess.run([h["command"], *h["args"]], env=env, input="{}", capture_output=True, text=True, encoding="utf-8").returncode for g in saved.values() for x in g for h in x["hooks"]]
    check("Claude can start the three saved commands on this system", runs == [0, 0, 0])
    look = "import runpy, sys; print(runpy.run_path(sys.argv[1])['HERMES'])"
    found = subprocess.run([sys.executable, "-c", look, str(home / ".claude" / "learning" / "scripts" / "skill_update_check.py")], env=env, capture_output=True, text=True, encoding="utf-8")
    check("monthly check finds the Hermes skills folder", found.stdout.strip() == str(hermes_dir(home) / "skills"))

    stop = lambda s, text="done", **k: hook(home, env, s, "Stop", last_assistant_message=text, **k).get("decision") == "block"
    check("codex: question only", not stop("a"))
    hook(home, env, "b", "PostToolUse", **patch("src/a.ts"))
    check("codex: change without review is sent back", stop("b"))
    hook(home, env, "b", "SubagentStart", agent_type="explorer")
    check("codex: another helper is not a review", stop("b"))
    check("codex: asks at most twice", not stop("b"))
    hook(home, env, "c", "PostToolUse", **patch("src/a.ts"))
    hook(home, env, "c", "SubagentStart", agent_type="reviewer")
    check("codex: reviewed", not stop("c"))
    hook(home, env, "c", "PostToolUse", tool_name="Bash", tool_input={"command": "sed -i s/a/b/ f.ts"})
    check("codex: change after the review", stop("c"))
    check("codex: explained skip", not stop("c", "Fixed.\nReview skipped: typo"))
    hook(home, env, "d", "PostToolUse", tool_name="Bash", tool_input={"command": "git status; ls 2>&1"})
    check("codex: read-only command", not stop("d"))
    strict = "C:/code/strict-app"
    hook(home, env, "e", "PostToolUse", cwd=strict, **patch("supabase/migrations/1.sql"))
    hook(home, env, "e", "SubagentStart", cwd=strict, agent_type="reviewer")
    check("codex: strict project database change needs the strict reviewer", stop("e", cwd=strict))
    hook(home, env, "e", "SubagentStart", cwd=strict, agent_type="second-reviewer")
    check("codex: strict project, second reviewer at normal effort is not enough", stop("e", cwd=strict))
    hook(home, env, "e", "SubagentStart", cwd=strict, agent_type="strict-reviewer")
    check("codex: strict project, strict reviewer", not stop("e", cwd=strict))
    hook(home, env, "f", "PostToolUse", cwd=strict, **patch("src/button.tsx"))
    hook(home, env, "f", "SubagentStart", cwd=strict, agent_type="reviewer")
    check("codex: ordinary file in a strict project", not stop("f", cwd=strict))

    # 2026-12-31: an unreviewed edit stays open until the right review of it ran or the user was told why not
    full = lambda s, text="done": hook(home, env, s, "Stop", last_assistant_message=text)
    user = lambda s: hook(home, env, s, "UserPromptSubmit", prompt="next")
    hook(home, env, "o1", "PostToolUse", **patch("src/a.test.ts"))
    first, second, third, fourth = full("o1"), full("o1"), full("o1"), full("o1")
    check("codex: the ask names the file, the last ask says so", "a.test.ts" in first.get("reason", "") and "last time I ask" in second.get("reason", ""))
    check("codex: giving up shows the file once", "a.test.ts" in third.get("systemMessage", "") and "decision" not in third and not fourth)
    user("o1")
    check("codex: asked again after a new message", stop("o1") and stop("o1") and not stop("o1"))
    hook(home, env, "o1", "PostToolUse", **patch("src/b.ts"))
    check("codex: a new edit without a message is asked about", stop("o1"))
    hook(home, env, "o2", "PostToolUse", **patch("src/a.ts"))
    check("codex: paused is enough for now", not stop("o2", "Not approved: paused, waiting on you"))
    user("o2")
    check("codex: paused, then a new message: asked again", stop("o2"))
    check("codex: a skip closes it", not stop("o2", "Review skipped: small"))
    user("o2")
    check("codex: and it stays closed", not stop("o2"))
    hook(home, env, "o2", "PostToolUse", **patch("src/new.ts"))
    late = full("o2")["reason"]
    check("codex: the next ask names skipped edits", "new.ts. Skipped earlier" in late and "a.ts" in late)

    verdict_strict = lambda s, text: hook(home, env, s, "SubagentStop", cwd=strict, agent_type="strict-reviewer", last_assistant_message="REVIEWER: gpt-6.3-astra\n" + text)
    hook(home, env, "j", "PostToolUse", cwd=strict, **patch("supabase/migrations/1.sql"))
    hook(home, env, "j", "SubagentStart", cwd=strict, agent_type="strict-reviewer")
    verdict_strict("j", "VERDICT: CHANGES NEEDED")
    hook(home, env, "j", "PostToolUse", cwd=strict, **patch("src/lib/helper.ts"))
    hook(home, env, "j", "SubagentStart", cwd=strict, agent_type="reviewer")
    check("codex: strict stays strict until the strict reviewer approves", stop("j", cwd=strict))
    hook(home, env, "j", "SubagentStart", cwd=strict, agent_type="strict-reviewer")
    verdict_strict("j", "VERDICT: APPROVED")
    check("codex: strict work approved", not stop("j", cwd=strict))
    hook(home, env, "j", "PostToolUse", cwd=strict, **patch("src/button.tsx"))
    hook(home, env, "j", "SubagentStart", cwd=strict, agent_type="reviewer")
    check("codex: ordinary work after that uses the normal reviewer", not stop("j", cwd=strict))
    commit = {"tool_name": "Bash", "tool_input": {"command": "git commit -m x && git push"}}
    said = lambda s, text, kind="reviewer", **k: hook(home, env, s, "SubagentStop", agent_type=kind, last_assistant_message=text, **k)
    hook(home, env, "g", "PostToolUse", **patch("src/a.ts"))
    hook(home, env, "g", "SubagentStart", agent_type="reviewer")
    said("g", "Bad.\nVERDICT: CHANGES NEEDED")
    check("codex: reviewer asked for changes", stop("g"))
    hook(home, env, "g", "PostToolUse", **patch("src/a.ts"))
    hook(home, env, "g", "SubagentStart", agent_type="reviewer")
    said("g", "Good.\nVERDICT: APPROVED")
    hook(home, env, "g", "PostToolUse", **commit)
    check("codex: commit after approval is fine", not stop("g"))
    hook(home, env, "g", "PostToolUse", tool_name="Bash", tool_input={"command": "sed -i s/a/b/ f.ts && git commit -am x"})
    check("codex: edit hidden in a commit", stop("g"))
    hook(home, env, "h", "PostToolUse", **commit)
    check("codex: commit without any review", stop("h"))
    ids = json.loads((ROOT / "models.json").read_text(encoding="utf-8"))["chatgpt"]
    fix = lambda s: hook(home, env, s, "PostToolUse", **patch("src/a.ts"))
    ask = lambda s, text, kind="reviewer", model=None: (hook(home, env, s, "SubagentStart", agent_type=kind), said(s, f"REVIEWER: {model or ids['second']['id']}\n{text}", kind))
    why = lambda s, text="done": hook(home, env, s, "Stop", last_assistant_message=text).get("reason", "")
    no, yes, sure = "VERDICT: CHANGES NEEDED", "VERDICT: APPROVED", "Second reviewer could not run: limit used up. The backup checked this instead."

    def two_no(s):
        for _ in range(2):
            fix(s)
            ask(s, no)
        fix(s)
    two_no("k1")
    check("codex: round 2 said no, all fixed: second reviewer", "spawn second-reviewer now" in why("k1"))
    ask("k1", yes)
    check("codex: a third round does not close it", "spawn second-reviewer now" in why("k1"))
    ask("k1", yes, "second-reviewer")
    check("codex: second reviewer approves", not why("k1"))
    two_no("k2")
    check("codex: Review skipped does not count, Not approved after one more ask", bool(why("k2", "Review skipped: small")) and not why("k2", "Not approved: open"))
    ask("p1", no)
    asked = [bool(why("p1")), bool(why("p1")), bool(full("p1"))]
    user("p1")
    check("codex: a review without any edit is asked about twice, not again after a message", asked == [True, True, False] and not full("p1"))
    two_no("k9")
    why("k9"), why("k9"), user("k9")
    check("codex: a new message does not ask again while the second reviewer is needed", not why("k9"))
    fix("k2")
    check("codex: the next task starts clean", "agent reviewer now" in why("k2"))
    two_no("k3")
    ask("k3", yes, "backup-reviewer")
    check("codex: backup without the line, then with it", "could not run" in why("k3") and not why("k3", sure))
    two_no("k4")
    ask("k4", yes, "second-reviewer", "some-other-model")
    check("codex: another model is not the second reviewer", "Another model" in why("k4"))
    two_no("k5")
    why("k5", "Not approved: paused, waiting on you")
    why("k5", "Not approved: paused, waiting on you")
    fix("k5")
    ask("k5", yes)
    check("codex: a pause keeps the round count", "spawn second-reviewer now" in why("k5"))
    two_no("k10")
    line = "Not approved: paused. Nothing is running. Next: you, choose when to run it."
    why("k10", line)
    why("k10", line)
    fix("k10")
    ask("k10", yes)
    check("codex: the new paused line keeps the round count too", "spawn second-reviewer now" in why("k10"))
    fix("k6")
    ask("k6", "VERDICT: Fixes")
    check("codex: anything but a clear approval is a no", "CHANGES NEEDED" in why("k6"))
    mig = lambda s: hook(home, env, s, "PostToolUse", cwd=strict, **patch("supabase/migrations/1.sql"))
    small = lambda s: hook(home, env, s, "PostToolUse", cwd=strict, **patch("src/button.tsx"))
    ends = lambda s, text="done": hook(home, env, s, "Stop", cwd=strict, last_assistant_message=text).get("reason", "")
    fix("m1")
    ask("m1", yes)
    mig("m1")
    ask("m1", yes)
    small("m1")
    ask("m1", yes)
    check("codex: a normal review never closes strict work", "strict-reviewer" in ends("m1"))
    mig("m2")
    hook(home, env, "m2", "SubagentStart", cwd=strict, agent_type="strict-reviewer")
    mig("m2")
    verdict_strict("m2", yes)
    small("m2")
    ask("m2", yes)
    check("codex: an approval of the older strict change does not count", "strict-reviewer" in ends("m2"))
    mig("m3")
    hook(home, env, "m3", "SubagentStart", cwd=strict, agent_type="strict-reviewer")
    hook(home, env, "m3", "SubagentStop", cwd=strict, agent_type="strict-reviewer", last_assistant_message="Looks good.")
    check("codex: strict reviewer without the two lines: asks for the lines", "VERDICT:" in ends("m3"))
    fix("m4")
    for who, text in (("a", no), ("b", yes)):
        hook(home, env, "m4", "SubagentStart", agent_type="reviewer", agent_id=who)
    for who, text in (("b", yes), ("a", no)):
        hook(home, env, "m4", "SubagentStop", agent_type="reviewer", agent_id=who, last_assistant_message=text)
    check("codex: two reviews at once, a yes does not hide the no", "CHANGES NEEDED" in why("m4"))
    two_no("m5")
    ask("m5", yes, "second-reviewer", ids["second"]["name"])
    check("codex: the model's written name counts too", not why("m5"))
    backup = tomllib.loads((home / ".codex" / "agents" / "backup-reviewer.toml").read_text(encoding="utf-8"))
    check("codex: backup reviewer has the backup model", (backup["model"], backup["model_reasoning_effort"]) == (ids["second_without_access"]["id"], ids["second_without_access"]["effort"]))
    push = {"tool_name": "Bash", "tool_input": {"command": "supabase db push"}}
    hook(home, env, "i", "PostToolUse", cwd=strict, **patch("src/a.ts"))
    hook(home, env, "i", "SubagentStart", cwd=strict, agent_type="reviewer")
    said("i", "VERDICT: APPROVED", cwd=strict)
    hook(home, env, "i", "PostToolUse", cwd=strict, **push)
    check("codex: database push in a strict project after a normal review", stop("i", cwd=strict))

    md = home / ".claude" / "CLAUDE.md"
    md.write_text("Mine first.\n\n" + md.read_text(encoding="utf-8") + "- Learned later.\n", encoding="utf-8")
    setup(home, "--yes", "--models", "claude", "--second", "no")
    text = md.read_text(encoding="utf-8")
    check("claude: your rules and learned lines survive a rerun", text.startswith("Mine first.") and text.count("- Learned later.") == 1 and text.count("## 3. Learned preferences") == 1 and text.count("workbench:start") == 1)
    r, _ = setup(home, "--models", "claude", stdin="y\n" + "n\n" * 30)
    check("files you keep are listed as possibly old", "CAREFUL" in r.stdout and "second-reviewer.md" in r.stdout and "Fable 5.2 high" in r.stdout)

print("FAILED" if bad else "ALL PASSED", count)
sys.exit(1 if bad else 0)
