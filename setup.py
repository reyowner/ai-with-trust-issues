"""Set up the workbench on this device. Run: python setup.py   (Python 3.11 or newer; on Mac and Linux: python3 setup.py)

It asks which subscription you have (Claude, ChatGPT or both), fills the matching models from models.json
into the rules, and copies everything to where Claude, Codex and Hermes read it. It never overwrites
silently: it asks first and keeps the old file next to the new one. Nothing is downloaded unless you use
--skills and say yes.

  python setup.py                          set up, or refresh after changing models.json
  python setup.py --models chatgpt         switch: claude, chatgpt or both
  python setup.py --skills                 also offer to download the listed skills and agents
  python setup.py --fix-paths              after restoring a private backup from another device of the same kind: replace the
                                           old user folder and Python path in the restored files
Answers without questions: --second yes|no (can you use the second model, Fable or Astra?), --hermes claude|chatgpt, --yes
Options for tests: --home, --hermes-home, --python, --old-home, --old-python
"""
import argparse
import datetime
import json
import os
import pathlib
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
STAMP = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
MARKS = ("<!-- workbench:start -->", "<!-- workbench:end -->")
SKIPPED = []  # files the user chose to keep, so they can still hold older rules or models
LABEL = {"claude": "Claude", "chatgpt": "ChatGPT/Codex"}


def hermes_folder():
    """Where Hermes keeps its files: the same rule Hermes itself uses."""
    if os.environ.get("HERMES_HOME", "").strip():
        return pathlib.Path(os.environ["HERMES_HOME"].strip()).expanduser()
    if sys.platform == "win32":
        return pathlib.Path(os.environ.get("LOCALAPPDATA") or pathlib.Path.home() / "AppData" / "Local") / "hermes"
    return pathlib.Path.home() / ".hermes"


def fwd(path):
    return str(path).replace("\\", "/")


def answer(question):
    try:
        return input(question).strip().lower()
    except EOFError:  # no answer possible, so nothing is replaced or downloaded
        return ""


def ask(question, yes):
    return yes or answer(f"{question} [y/N] ") in ("y", "yes")


def put(target, text, yes):
    """Write text to target. An existing different file is kept as <name>.before-<time>."""
    if target.exists():
        if target.read_text(encoding="utf-8").replace("\r\n", "\n") == text:
            return print("same     ", target)
        if not ask(f"{target} already exists and is different. Replace it (the old one is kept)?", yes):
            SKIPPED.append(target)
            return print("skipped  ", target)
        shutil.copy2(target, target.with_name(f"{target.name}.before-{STAMP}"))
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8", newline="\n")
    print("written  ", target)


def put_block(target, block, yes):
    """Add our part to a rules file between two markers, and leave the rest of the file alone."""
    old = target.read_text(encoding="utf-8").replace("\r\n", "\n") if target.exists() else ""
    if MARKS[0] in old and MARKS[1] in old:
        before, after = old[:old.index(MARKS[0])], old[old.index(MARKS[1]) + len(MARKS[1]):]
    else:
        before, after = old, ""
    put(target, (before.rstrip() + f"\n\n{MARKS[0]}\n{block.strip()}\n{MARKS[1]}\n" + (f"\n{after.strip()}\n" if after.strip() else "")).lstrip(), yes)


def load(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def choose(a, models):
    """Decide which subscriptions and models to use, and return the saved choices."""
    saved = load(a.home / ".ai-workbench" / "config.json")
    found = [k for k, d in (("claude", ".claude"), ("chatgpt", ".codex")) if (a.home / d).is_dir()]
    subs = {"claude": ["claude"], "chatgpt": ["chatgpt"], "both": ["claude", "chatgpt"]}.get(a.models) or saved.get("subscriptions")
    if not subs:
        guess = found or ["claude"]
        number = "3" if len(guess) == 2 else "1" if guess == ["claude"] else "2"
        print("Which subscription do you have?  1 Claude   2 ChatGPT (Codex)   3 both")
        print("Found on this device:", ", ".join(LABEL[k] for k in found) or "neither yet")
        pick = number if a.yes else answer(f"Number [{number}]: ") or number
        subs = {"1": ["claude"], "2": ["chatgpt"], "3": ["claude", "chatgpt"]}.get(pick)
        if not subs:
            sys.exit("Please run setup.py again and answer 1, 2 or 3.")
    second = dict(saved.get("second_access") or {})
    for sub in subs:
        if a.second:
            second[sub] = a.second == "yes"
        elif sub not in second or not a.yes:
            strong, other = models[sub]["second"]["name"], models[sub]["second_without_access"]
            print(f"\nLook in the model picker of {LABEL[sub]}. Without {strong}, {other['name']} at {other['effort']} is used instead.")
            reply = "" if a.yes else answer(f"Can you pick {strong} at {models[sub]['second']['effort']} effort? [{'Y/n' if second.get(sub) else 'y/N'}] ")
            second[sub] = reply in ("y", "yes") if reply else bool(second.get(sub))  # Enter keeps the last answer
    hermes = a.hermes or saved.get("hermes_provider")
    if hermes not in subs:
        hermes = subs[0]
    return {**saved, "subscriptions": subs, "second_access": second, "hermes_provider": hermes, "strict_projects": saved.get("strict_projects", [])}


def roles(models, sub, second):
    """The models for one subscription, with the second reviewer swapped if there is no access."""
    m = dict(models[sub])
    if not second:
        m["second"] = m["second_without_access"]
    return m


def filler(a, m, agents_dir):
    values = {"{{HOME}}": fwd(a.home), "{{HERMES}}": fwd(a.hermes_home), "{{PYTHON}}": fwd(a.python),
              "{{AGENTS_DIR}}": agents_dir, "{{PROVIDER}}": m["provider"], "{{SECOND_STRICT_EFFORT}}": m["second"]["strict_effort"],
              "{{BACKUP}}": m["second_without_access"]["name"], "{{BACKUP_ID}}": m["second_without_access"]["id"],
              "{{BACKUP_EFFORT}}": m["second_without_access"]["effort"]}
    for key in ("main", "reviewer", "second", "routine", "lookup"):
        up = key.upper()
        values |= {f"{{{{{up}}}}}": m[key]["name"], f"{{{{{up}_ID}}}}": m[key]["id"], f"{{{{{up}_EFFORT}}}}": m[key]["effort"]}

    def read(path):
        text = path.read_text(encoding="utf-8")
        for key, value in values.items():
            text = text.replace(key, value)
        left = re.findall(r"\{\{[A-Z_]+\}\}", text)
        if left:
            sys.exit(f"{path} has a placeholder setup.py does not know: {left[0]}")
        return text
    read.values = values
    return read


def add_hooks(current, ours):
    """Add our hooks to existing ones. An older copy of the same script is replaced, everything else stays."""
    for event, groups in ours.items():
        names = {re.search(r"(\w+\.py)", json.dumps(h)).group(1) for g in groups for h in g["hooks"]}
        have = current.setdefault("hooks", {}).get(event, [])
        for g in have:
            g["hooks"] = [h for h in g["hooks"] if not any(n in json.dumps(h) for n in names)]
        current["hooks"][event] = [g for g in have if g["hooks"]] + groups


def visible(files):
    """Leave out hidden files, such as the .DS_Store a Mac puts in folders you open."""
    return sorted(f for f in files if not f.name.startswith("."))


def own_skills():
    """The skills that are written in this repo, not linked."""
    return sorted((HERE / "skills").glob("*/SKILL.md"))


def put_skills(folder, read, yes):
    for src in own_skills():
        put(folder / src.parent.name / "SKILL.md", read(src), yes)


def install_claude(a, read):
    claude = a.home / ".claude"
    for src in visible((HERE / "claude").rglob("*")):
        target = claude / src.relative_to(HERE / "claude")
        if src.name == "config.json" and target.exists():
            print("kept     ", target)  # your own choices
        elif src.name == "CLAUDE.md":
            # The learned part goes after our block and is written once, because the weekly curator adds to it.
            rules, learned = read(src).split("## 3. Learned preferences", 1)
            put_block(target, rules, a.yes)
            if target not in SKIPPED and "Learned preferences" not in target.read_text(encoding="utf-8"):
                with target.open("a", encoding="utf-8", newline="\n") as f:
                    f.write("\n## 3. Learned preferences" + learned)
        elif src.is_file() and "__pycache__" not in src.parts and src.name != "settings.template.json":
            put(target, read(src), a.yes)
    settings, ours = claude / "settings.json", json.loads(read(HERE / "claude" / "settings.template.json"))
    current = load(settings)
    for kind, rules in ours["permissions"].items():
        have = current.setdefault("permissions", {}).setdefault(kind, [])
        have += [r for r in rules if r not in have]
    add_hooks(current, ours["hooks"])
    current.setdefault("alwaysThinkingEnabled", ours["alwaysThinkingEnabled"])
    put(settings, json.dumps(current, indent=2, ensure_ascii=False) + "\n", a.yes)
    put_skills(claude / "skills", read, a.yes)


def install_codex(a, read, strict_effort):
    codex, work = a.home / ".codex", a.home / ".ai-workbench" / "codex"
    put_block(codex / "AGENTS.md", read(HERE / "codex" / "AGENTS-additions.md"), a.yes)
    # The same reviewer texts as Claude, in Codex's format. In Codex the effort in the file wins over the effort in
    # the request, so strict work gets its own agent. Codex reviewers have the same file access as the chat.
    for name, source in (("reviewer", "reviewer"), ("second-reviewer", "second-reviewer"), ("strict-reviewer", "second-reviewer"),
                         ("backup-reviewer", "second-reviewer")):
        _, head, body = read(HERE / "claude" / "agents" / f"{source}.md").split("---\n", 2)
        field = dict(line.split(": ", 1) for line in head.strip().split("\n"))
        # In Claude the second reviewer also does strict work, so its description would mislead Codex.
        field["description"] = {
            "reviewer": "The normal reviewer. Use before showing a plan or opening a PR, and to approve finished work. Up to 2 rounds. "
                        "For database, login or security work in a strict project use strict-reviewer instead. Changes nothing.",
            "second-reviewer": "Always use when round 2 of reviewer did not end with approval, even if everything looks fixed, or when the user "
                               "asks for a second review. For strict projects use strict-reviewer. Changes nothing.",
            "backup-reviewer": "Use only when second-reviewer cannot run. A weaker check: the same model as the worker. Never for database, login "
                               "or security work in a strict project. Changes nothing.",
            "strict-reviewer": "Use for every review of database, login or security work in a strict project, from the first round. Changes nothing."}[name]
        if name == "strict-reviewer":
            field["effort"] = strict_effort
        if name == "backup-reviewer":
            field["model"], field["effort"] = read.values["{{BACKUP_ID}}"], read.values["{{BACKUP_EFFORT}}"]
        toml = "\n".join([f"name = {json.dumps(name)}", f"description = {json.dumps(field['description'], ensure_ascii=False)}",
                          f"model = {json.dumps(field['model'])}", f"model_reasoning_effort = {json.dumps(field['effort'])}",
                          f"developer_instructions = '''\n{body.strip()}\n'''"])
        put(codex / "agents" / f"{name}.toml", toml + "\n", a.yes)
    put(work / "review_check.py", read(HERE / "codex" / "review_check.py"), a.yes)
    put(work / "review_gate.py", read(HERE / "claude" / "learning" / "scripts" / "review_gate.py"), a.yes)
    current = load(codex / "hooks.json")
    script = fwd(work / "review_check.py")
    if sys.platform == "win32":  # "python" and not the full path: a command that starts with a quoted path fails in PowerShell
        command = f'python -X utf8 "{script}"'
    else:  # the full path, because many Macs and Linux computers have no command called "python"
        command = f"{shlex.quote(str(a.python))} -X utf8 {shlex.quote(script)}"
    hook = {"type": "command", "command": command, "timeout": 20}
    add_hooks(current, {event: [{"hooks": [hook]}] for event in ("PostToolUse", "UserPromptSubmit", "SubagentStart", "SubagentStop", "Stop")})
    put(codex / "hooks.json", json.dumps(current, indent=2, ensure_ascii=False) + "\n", a.yes)
    put_skills(a.home / ".agents" / "skills", read, a.yes)


def install_hermes(a, read):
    hermes = a.hermes_home
    for src in visible((HERE / "hermes" / "plugins" / "review-gate").glob("*.*")):
        put(hermes / "plugins" / "review-gate" / src.name, read(src), a.yes)
    put_skills(hermes / "skills" / "productivity", read, a.yes)
    put(a.home / ".ai-workbench" / "hermes-moa-presets.yaml", read(HERE / "hermes" / "moa-presets.yaml"), a.yes)
    put_block(hermes / "SOUL.md", read(HERE / "hermes" / "SOUL-additions.md"), a.yes)


def install(a):
    models = load(HERE / "models.json")
    c = choose(a, models)
    use = {sub: roles(models, sub, c["second_access"][sub]) for sub in c["subscriptions"]}
    agents_dir = "~/.claude/agents" if "claude" in use else "~/.ai-workbench/agents"
    hm = use[c["hermes_provider"]]
    c["hermes_models"] = {"reviewer": hm["reviewer"], "second": hm["second"], "backup": hm["second_without_access"]}
    put(a.home / ".ai-workbench" / "config.json", json.dumps(c, indent=2) + "\n", True)
    print()
    if "claude" in use:
        install_claude(a, filler(a, use["claude"], agents_dir))
    if "chatgpt" in use:
        install_codex(a, filler(a, use["chatgpt"], agents_dir), use["chatgpt"]["second"]["strict_effort"])
    hermes = (a.hermes_home / "config.yaml").exists()
    if hermes:
        install_hermes(a, filler(a, use[c["hermes_provider"]], agents_dir))
    print("\nModels now in use")
    for sub, m in use.items():
        print(f"  {LABEL[sub]}: " + ", ".join(f"{job} {m[k]['name']} {m[k]['effort']}" for job, k in (("main", "main"), ("reviewer", "reviewer"), ("second reviewer", "second"), ("routine", "routine"), ("lookups", "lookup"))))
    if hermes:
        m = use[c["hermes_provider"]]
        print(f"  Hermes uses {LABEL[c['hermes_provider']]}. Run these commands one at a time to finish it:\n")
        for key, value in (("model.provider", m["provider"]), ("model.default", m["main"]["id"]), ("agent.reasoning_effort", m["main"]["effort"]), ("skills.index_desc_limit", "240")):
            print(f"  hermes config set {key} {value}")
        print("  hermes plugins enable review-gate\n  hermes sessions refresh-prompts")
    else:
        print("  Hermes was not found, so its files were skipped. Install it, then run this again.")
    folder = a.home / (".claude/agents" if "claude" in use else ".ai-workbench/agents")
    if not a.skills and not (folder / "database-reviewer.md").exists():
        print("\nThe helper agents named in the rules are not here yet. Run this again with --skills to download them.")
    if SKIPPED:
        print("\nCAREFUL: you kept these files, so they can still hold older rules or models:")
        for f in SKIPPED:
            print("  ", f)
    return c


def download_skills(a, c):
    """Get the listed skills and agents from their makers. Existing ones are never replaced."""
    items = json.loads((HERE / "skills" / "sources.json").read_text(encoding="utf-8"))
    has_claude, has_codex = ("claude" in c["subscriptions"]), ("chatgpt" in c["subscriptions"])
    has_hermes = (a.hermes_home / "config.yaml").exists()
    by_repo = {}
    for item in items:
        places = []
        if item["kind"] == "agent":
            places.append(a.home / (".claude/agents" if has_claude else ".ai-workbench/agents"))
        else:
            places += [a.home / ".claude" / "skills"] if has_claude and "claude" in item["tools"] else []
            places += [a.home / ".agents" / "skills"] if has_codex and "codex" in item["tools"] else []
            places += [a.hermes_home / "skills" / "workbench-imports"] if has_hermes and "hermes" in item["tools"] else []
        name = item["name"] + (".md" if item["kind"] == "agent" else "")
        targets = [p / name for p in places if not (p / name).exists()]
        if targets:
            by_repo.setdefault((item["repo"], item["commit"]), []).append((item, targets))
    print(f"\n{sum(map(len, by_repo.values()))} skills and agents are missing, from {len(by_repo)} project versions.")
    print("A skill is instructions the AI will follow. Only download from projects you trust.")
    for (repo, commit), wanted in sorted(by_repo.items()):
        if not ask(f"Download {len(wanted)} from github.com/{repo}?", a.yes):
            continue
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            git = ["git", "-C", tmp, "-c", "core.longpaths=true", "-c", "core.symlinks=false"]
            steps = (["init", "-q"], ["fetch", "-q", "--depth", "1", f"https://github.com/{repo}.git", commit], ["checkout", "-q", "FETCH_HEAD"])
            if any(subprocess.run(git + step).returncode for step in steps):
                print("FAILED   ", repo, "(nothing from this project was installed)")
                continue
            root = pathlib.Path(tmp)
            licences = [f for f in root.iterdir() if f.is_file() and re.match(r"(licen[cs]e|notice)", f.name, re.I)]
            for item, targets in wanted:
                src = root / item["path"]
                if not src.exists():
                    print("MISSING  ", item["name"], "in", repo)
                    continue
                for target in targets:
                    if target.exists():  # another project already provided this name
                        print("skipped  ", target)
                        continue
                    target.parent.mkdir(parents=True, exist_ok=True)
                    if src.is_dir():
                        shutil.copytree(src, target)
                        for f in licences:
                            if not (target / f.name).exists():
                                shutil.copy2(f, target / f.name)
                    else:
                        shutil.copy2(src, target)
                    print("installed", target)


def fix_paths(a):
    """Replace another device's user folder and Python path in restored files."""
    old_home = (a.old_home or answer("User folder on the OLD device, for example C:/Users/old-name: ")).strip().rstrip("\\/")
    old_python = (a.old_python if a.old_python is not None else answer("Python path on the OLD device (Enter to skip): ")).strip()
    pairs = [(o, n) for o, n in ((old_home, a.home), (old_python, a.python)) if o]
    files = [a.home / ".claude" / "settings.json", a.home / ".codex" / "hooks.json", a.hermes_home / "config.yaml"]
    files += (a.home / ".claude" / "scheduled-tasks").glob("*/SKILL.md")
    for f in files:
        if not f.exists():
            continue
        text = new = f.read_text(encoding="utf-8")
        for old, now in pairs:
            o, n = fwd(old), fwd(now)
            # The same path can be written C:/a, C:\a, or C:\\a (inside JSON).
            for sep in ("\\\\", "\\", "/"):
                new = re.sub(re.escape(o.replace("/", sep)), lambda _: n.replace("/", sep), new, flags=re.I)
        if new != text:
            put(f, new, a.yes)
        if old_home and fwd(old_home).lower() in re.sub(r"\\+", "/", new).lower() and fwd(old_home).lower() not in fwd(a.home).lower():
            print("CHECK    ", f, "still mentions the old folder")


def main():
    if sys.version_info < (3, 11):
        sys.exit(f"This needs Python 3.11 or newer. You started it with {sys.version.split()[0]}. Get a newer one from https://www.python.org/downloads/")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--models", choices=["claude", "chatgpt", "both"])
    p.add_argument("--second", choices=["yes", "no"])
    p.add_argument("--hermes", choices=["claude", "chatgpt"])
    p.add_argument("--skills", action="store_true")
    p.add_argument("--fix-paths", action="store_true")
    p.add_argument("--yes", action="store_true")
    p.add_argument("--home", type=pathlib.Path, default=pathlib.Path.home())
    p.add_argument("--hermes-home", type=pathlib.Path, default=hermes_folder())
    p.add_argument("--python", default=sys.executable)
    p.add_argument("--old-home")
    p.add_argument("--old-python")
    a = p.parse_args()
    if a.fix_paths:
        return fix_paths(a)
    choices = install(a)
    if a.skills:
        download_skills(a, choices)


if __name__ == "__main__":
    main()
