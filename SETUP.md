# Set up a new device

For Windows 11, Mac and Linux. Takes about an hour, mostly installing and signing in.

It was made on Windows. On Mac and Linux, setup and its tests run automatically on GitHub's machines, but nobody has used it there with the real apps yet.

**On a Mac or Linux:**

- Type `python3` where this guide says `python`. Check it first with `python3 --version`. The one that comes with the system is often older than 3.11, for example on a Mac or Ubuntu 22.04. Then install a newer one and use its name, such as `python3.13`.
- Don't use `sudo` for setup. It would put the files in the wrong user folder.
- After you update Python, run setup again, because the checks remember where Python is.
- The Claude desktop app for Linux is a [beta for Ubuntu and Debian](https://code.claude.com/docs/en/desktop-linux).

## 1. Install the programs

| Needed for | Programs |
|---|---|
| Your AI, one or both | [Claude desktop app](https://claude.com/download), or [Codex](https://developers.openai.com/codex) for ChatGPT |
| Everything | [Git](https://git-scm.com/downloads), [Python](https://www.python.org/downloads/) 3.11 or newer (on Windows, tick "Add to PATH") |
| Skills and the monthly check | [GitHub CLI](https://cli.github.com) |
| Hermes | [Hermes Agent](https://github.com/NousResearch/hermes-agent) |
| Web projects | [Node.js](https://nodejs.org) (LTS), [Docker Desktop](https://www.docker.com/products/docker-desktop/), [Supabase CLI](https://supabase.com/docs/guides/local-development) |
| Reverse engineering (optional) | [REA](https://github.com/morluto/rea) |
| Android apps | [Android Studio](https://developer.android.com/studio) with a Java JDK; set `JAVA_HOME` and `ANDROID_HOME` |

## 2. Sign in

Sign in yourself. Never put a password or key in this repo.

- Claude, Codex, or both. Open each one once, so its folder exists
- Hermes: run `hermes model`, and connect the Claude or ChatGPT account
- GitHub: `gh auth login`

If you use more than one GitHub account, check which one is active with `gh auth status`. Git also needs a name and email. GitHub's no-reply address, found under Settings, Emails, keeps your real one private.

## 3. Get this repo

```shell
git clone https://github.com/reyowner/ai-with-trust-issues.git
```

```shell
cd ai-with-trust-issues
```

## 4. Run the setup

Close Claude, Codex and Hermes first.

```shell
python setup.py --skills
```

It asks which subscription you have, and whether the second model (Fable for Claude, Astra for ChatGPT) is in your model picker. If you are not sure, answer no. Run setup again any time to change an answer; Enter keeps the last one. If you have both subscriptions, Hermes uses Claude; add `--hermes chatgpt` to change that.

It asks before replacing a file and keeps the old one. For each project in the skill list, it asks before downloading. Answer no to any you don't trust.

## 5. Finish Hermes

Skip this if you do not use Hermes. Setup prints a few `hermes` commands at the end. Run them one at a time. They set the main model and turn on the review check.

Optional: for the `/moa` advisor presets, paste `.ai-workbench/hermes-moa-presets.yaml` from your user folder into the file shown by `hermes config path`.

Hermes archives skills it wrote itself after 30 unused days. Protect one you want to keep with `hermes curator pin <name>`.

## 6. Finish Claude or Codex

**Strict projects, for all tools:** in `.ai-workbench/config.json` in your user folder, add part of the folder name of any project where database, login and security work must go to the second reviewer, for example `"strict_projects": ["my-app"]`.

### Codex

1. In the model picker, choose GPT-6.2 Sol and medium effort.
2. Codex does not run a new hook until you trust it. In the Codex command line, type `/hooks`; in the app, look for "Review hooks" or Settings, Hooks. Read the four `review_check.py` entries and trust them. Until then the automatic review check is off. If setup changes them later, Codex asks you to trust them again. After you download a newer version of this repo, run setup again so the rules and the checks match.

The learning check, the weekly curator and the monthly skill check are for Claude only.

### Claude

1. In the app, choose Opus 5.6 and medium effort as the default.
2. **Scheduled tasks:** look in the app's Scheduled section. If these are missing, ask Claude to create them from the files in `.claude/scheduled-tasks`:

| Task | When |
|---|---|
| `weekly-learning-curator` | Sundays, 8:00 PM |
| `monthly-skill-update-check` | 1st of the month, 10:00 AM |

3. **Connectors:** reconnect the services you use, such as Gmail, Google Calendar, Google Drive, Linear and Supabase, in the app's settings.
4. Build the source list for the monthly check (needs `gh`):

```shell
python "$HOME/.claude/learning/scripts/skill_update_check.py" --build
```

## 7. Restore the private backup, if you have one

Memory notes, chats, edited skills, projects' private data and keys are not in this repo. If you made a backup on the old device:

1. Close Claude and Hermes, then restore the files.
2. Always run this next. It works between two devices of the same kind, for example Windows to Windows. From Windows to a Mac or Linux, run setup fresh and copy only your notes and skills by hand. It asks for the old user folder and the old Python path. To find them, open the restored `.claude/settings.json` in your user folder and look under `hooks`:

```shell
python setup.py --fix-paths
```

3. If `.claude/CLAUDE.md`, `.codex/AGENTS.md` or Hermes' `SOUL.md` from the backup has an older copy of these rules without `workbench:start` markers, remove that older copy after running setup, or both will apply.
4. Keep your work folder at the same path as before. Claude files its notes and chats under that path.

**Before you reset a device:** make that backup and store it somewhere else. Check every project for work that is not on GitHub, and copy any app signing keys. If a signing key is lost, new versions of the app may not install over the old one.

## 8. Check that it works

```shell
python tests/test_review_checks.py
```

```shell
python tests/test_setup.py
```

Both should end with `ALL PASSED`. Then open a new chat in each tool and ask: "Which model reviews your work, and at what effort?" The answer should match the list setup printed.

## Change models later

Edit `models.json`, or switch subscriptions, then run setup again. It updates the rules, the reviewers and the checks together:

```shell
python setup.py --skills --models both
```

If you keep an old file when it asks, setup lists it at the end, because it can still name the old models. Open a new chat afterwards. Files from tools you no longer use stay where they are.

## Keep this repo current

After changing a rule, copy the change here too. Before every push, check that no names, emails, company details or keys got in.
