"""Report which installed skills have a newer version at their source. Never installs or changes a skill.

Why: the user wants useful skills kept and current, but a skill is instructions the AI follows, so every
update is read and approved first, and local edits must survive.
Use:  python skill_update_check.py            print the report
      python skill_update_check.py --build    match installed skills to the REPOS below and rewrite the source list
      python skill_update_check.py --seen A claude:B  the user decided about A (both tools) and B (Claude only); stay quiet until their source changes again
Source list: ~/.claude/learning/skill-sources.json. Needs the signed-in `gh` command. Compares every
file in the skill's folder at the source. Always assume our copy holds the user's own edits when merging an update.
"""
import base64, collections, difflib, glob, hashlib, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

HOME = os.path.expanduser("~")


def hermes_folder():
    """Where Hermes keeps its files: the same rule Hermes itself uses."""
    if os.environ.get("HERMES_HOME", "").strip():
        return os.path.expanduser(os.environ["HERMES_HOME"].strip())
    if sys.platform == "win32":
        return os.path.join(os.environ.get("LOCALAPPDATA") or os.path.join(HOME, "AppData", "Local"), "hermes")
    return os.path.join(HOME, ".hermes")


HERMES = os.path.join(hermes_folder(), "skills")
LIST = os.path.join(HOME, ".claude", "learning", "skill-sources.json")
REPOS = ("anthropics/skills mattpocock/skills cloudflare/skills vercel-labs/skills vercel-labs/agent-skills "
         "DietrichGebert/ponytail JuliusBrussee/caveman affaan-m/ECC NousResearch/hermes-agent blader/humanizer "
         "nextlevelbuilder/ui-ux-pro-max-skill openai/skills morluto/rea expo/skills "
         "anthropics/knowledge-work-plugins phaserjs/skills CloudAI-X/threejs-skills gamedev-skills/awesome-gamedev-agent-skills").split()
# Source checked by hand because it was rewritten or renamed there: our name -> (repo, name at the source).
CONFIRMED = {"wrangler": ("cloudflare/skills", "wrangler"), "cloudflare": ("cloudflare/skills", "cloudflare"),
             "workers-best-practices": ("cloudflare/skills", "workers-best-practices"),
             "supabase-postgres-patterns": ("affaan-m/ECC", "postgres-patterns")}
OURS = {"clear-prompt", "full-sweep", "app-version-cycle", "ticket-close-out", "publish-episode"}  # written here, so there is no source to check; add your own skills


def gh(path):
    p = subprocess.run(["gh", "api", path], capture_output=True, text=True, encoding="utf-8")
    return json.loads(p.stdout) if p.returncode == 0 else None


def relative(path):
    """The path inside the user folder, or the full path when Hermes is on another drive."""
    try:
        return os.path.relpath(path, HOME)
    except ValueError:
        return path


def fingerprints(path):
    raw = open(path, "rb").read()
    return {hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest() for b in (raw, raw.replace(b"\r\n", b"\n"))}


def installed():
    for f in glob.glob(os.path.join(HOME, ".claude", "skills", "*", "SKILL.md")):
        yield "claude", os.path.basename(os.path.dirname(f)), f
    for f in glob.glob(os.path.join(HERMES, "**", "SKILL.md"), recursive=True):
        if ".archive" not in f:
            yield "hermes", os.path.basename(os.path.dirname(f)), f


def folder_matches(skill_file, tree, path):
    """True only when every file of the skill at the source is identical to ours, not just SKILL.md."""
    root, base = os.path.dirname(skill_file), path.rsplit("/", 1)[0] + "/"
    pairs = [(os.path.join(root, p[len(base):]), p, s) for p, s in tree.items() if p.startswith(base)]
    folders = {p.rsplit("/", 1)[0] for p in tree}
    return all(p in folders or os.path.isfile(f) and s in fingerprints(f) for f, p, s in pairs)


def trees(repos):
    """Return {repo: {path: hash}}; a repo that cannot be read in full maps to None so it is reported, never skipped."""
    got = ThreadPoolExecutor(8).map(lambda r: (r, gh(f"repos/{r}/git/trees/HEAD?recursive=1")), repos)
    return {r: {x["path"]: x["sha"] for x in t["tree"]} if t and not t.get("truncated") else None for r, t in got}


def build():
    old = json.load(open(LIST, encoding="utf-8")) if os.path.exists(LIST) else {}
    all_trees, index = trees(REPOS), collections.defaultdict(list)
    if None in all_trees.values():
        sys.exit("Stopped, could not read: " + ", ".join(r for r, t in all_trees.items() if t is None))
    for repo, tree in all_trees.items():
        for path, sha in tree.items():
            if path.endswith("/SKILL.md"):
                index[path.split("/")[-2]].append((repo, path, sha))

    def match(item):
        tool, name, f = item
        mine, text, best = fingerprints(f), open(f, encoding="utf-8", errors="replace").read(), (0, None)
        known = CONFIRMED.get(name)
        for repo, path, sha in index.get(known[1] if known else name.split("--")[-1], []):
            if known and repo != known[0]:
                continue
            if sha in mine:
                best = (1, (repo, path, sha))
                break
            blob = gh(f"repos/{repo}/git/blobs/{sha}")
            theirs = base64.b64decode(blob["content"]).decode("utf-8", "replace") if blob else ""
            score = difflib.SequenceMatcher(None, text.split(), theirs.split(), autojunk=False).ratio()
            best = max(best, (score, (repo, path, sha)))
        key = f"{tool}:{relative(f)}".replace("\\", "/")
        was = old.get(key, {})
        # Under 30% shared text means it only has the same name. Keep a source we already knew: it may have been rewritten.
        src = best[1][:2] if best[0] >= 0.3 or known and best[1] else (was["repo"], was["path"]) if was.get("repo") else None
        same = bool(src) and best[0] == 1 and folder_matches(f, all_trees[src[0]], src[1])
        origin = ("ours" if name in OURS else "copy of a Claude agent" if "/claude-agents/" in key else
                  "source known" if src else "unknown")
        return key, {"skill": name, "tool": tool, "origin": origin,
                     "repo": src and src[0], "path": src and src[1], "match": round(best[0], 2),
                     "seen": was.get("seen") or (same and all_trees[src[0]].get(src[1].rsplit("/", 1)[0]) or None)}

    data = dict(sorted(ThreadPoolExecutor(12).map(match, installed())))
    json.dump(data, open(LIST, "w", encoding="utf-8"), indent=1)
    for tool in ("claude", "hermes"):
        rows = [v for v in data.values() if v["tool"] == tool]
        print(tool, len(rows), "skills,", sum(bool(v["repo"]) for v in rows), "with a known source")
        print("  no source:", ", ".join(sorted(v["skill"] for v in rows if not v["repo"])))


def report(mark=()):
    data = json.load(open(LIST, encoding="utf-8"))
    now = trees({v["repo"] for v in data.values() if v["repo"]})
    newer, unchecked, known = collections.defaultdict(list), collections.defaultdict(list), {k.split(":", 1)[1] for k in data}
    wanted = {m for m in mark}
    for key, v in data.items():
        f = os.path.join(HOME, key.split(":", 1)[1])
        if not os.path.exists(f):
            print("MISSING (was it removed?):", key)
            continue
        tree = now.get(v["repo"]) if v["repo"] else None
        if not v["repo"]:
            unchecked[v["origin"]].append(v["skill"])
        if not tree:
            continue
        sha, folder = tree.get(v["path"]), tree.get(v["path"].rsplit("/", 1)[0])
        if sha is None:
            print("GONE at the source, keep ours:", v["skill"], v["repo"])
        elif v["skill"] in mark or f"{v['tool']}:{v['skill']}" in mark:
            v["seen"] = folder
            wanted -= {v["skill"], f"{v['tool']}:{v['skill']}"}
        elif folder != v["seen"]:  # "seen" is set only for an identical copy or one the user decided about
            newer[v["repo"]].append(f"{v['skill']} ({v['tool']}, {round(v['match'] * 100)}% same SKILL.md when listed)")
    if mark:
        json.dump(data, open(LIST, "w", encoding="utf-8"), indent=1)
        print("Marked as decided:", ", ".join(sorted(set(mark) - wanted)) or "none")
        return print("NOT marked, no such checked skill:", ", ".join(sorted(wanted))) if wanted else None
    for repo in [r for r, t in now.items() if t is None]:
        print("COULD NOT READ, so not checked:", repo)
    for repo, names in sorted(newer.items()):
        print(f"\nDIFFERENT AT SOURCE {repo} ({len(names)}):", "; ".join(sorted(names)))
    for origin, names in sorted(unchecked.items()):
        print(f"\nNOT CHECKED, {origin} ({len(names)}):", ", ".join(sorted(names)))
    fresh = [n for t, n, f in installed() if relative(f).replace("\\", "/") not in known]
    print("\nNOT IN THE LIST YET:", ", ".join(fresh) or "none")
    usage_file = os.path.join(HERMES, ".usage.json")
    usage = json.load(open(usage_file, encoding="utf-8")) if os.path.exists(usage_file) else {}
    loose = [k for k, v in usage.items() if v.get("created_by") == "agent" and not v.get("pinned")]
    print("HERMES SKILLS NOT PROTECTED FROM ARCHIVING:", ", ".join(loose) or "none")


if __name__ == "__main__":
    if "--build" in sys.argv:
        build()
    else:
        report(sys.argv[sys.argv.index("--seen") + 1:] if "--seen" in sys.argv else ())
