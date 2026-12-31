<p align="center">
  <img src="assets/trust-me.svg" width="100%" alt="Small eyes say: It works. Trust me. Big eyes narrow and say: Show me. The small eyes say: Here is the proof. The big eyes open and say: Okay. Your call, human.">
</p>

<h1 align="center">ai-with-trust-issues</h1>

<p align="center">
  <b>My AI has trust issues. On purpose.</b><br>
  One AI does the work. Another one asks for proof. I make the decisions.
</p>

<p align="center">
  <a href="#try-it">Try it</a> |
  <a href="#how-it-works">How it works</a> |
  <a href="#messy-prompts-are-fine">Messy prompts are fine</a> |
  <a href="#what-it-cannot-do">What it cannot do</a> |
  <a href="skills/README.md">All 146 skills</a>
</p>

AI loves the word "done". I kept asking "are you sure?", and sometimes it wasn't. So I gave that question to another AI.

This is my whole setup for **Claude**, **Codex** and **Hermes**: the rules they follow, who reviews the work, the checks that notice a skipped review, and skills that start when you talk the way you normally talk. Use it with a Claude subscription, a ChatGPT subscription (Codex), or both.

## Try it

You need Windows 11, a Mac or Linux, [Git](https://git-scm.com/downloads), [Python](https://www.python.org/downloads/) 3.11 or newer, and Claude or Codex. Close your AI apps first, then run these one at a time:

```shell
git clone https://github.com/reyowner/ai-with-trust-issues.git
```

```shell
cd ai-with-trust-issues
```

```shell
python setup.py --skills
```

On a Mac or Linux, type `python3` instead of `python`, here and everywhere else in the guides.

It asks which subscription you have and fills in the right models. It asks before it replaces a file, keeps the old one, and asks before every download. A few steps after that are done by hand, so follow [SETUP.md](SETUP.md), which also covers a brand new device.

These are my rules, written for how I work. Read [the main one](claude/CLAUDE.md) and change what doesn't fit you.

## How it works

1. **One AI does the work.** For anything that gets a review, it first writes down what "done" looks like. It is told to show proof, not only say "done".
2. **A reviewer looks at it.** It gets that "done when" list, my own words, the source files and the raw evidence, never the worker's opinion. It has up to 2 rounds and stops once it approves. Small things that are easy to undo skip this step.
3. **Round 2 still says no?** A second reviewer always steps in, a different model if your plan has one. It checks the open problems and every fix made since, even when the AI says it's all fixed. Up to 3 rounds.
4. **Still not approved?** It stops and comes to me.

Round 1 checks everything. Later rounds check only the open problems, the fixes and what they touch. And if a fix causes a new bug, the AI looks for a simpler design instead of patching the patch.

Why step 3 is strict: an AI once fixed the last problems itself, called them closed, and its fix had opened a new one.

An important claim without proof counts as an open problem. And if the AI changes files and forgets the review, an automatic check sends it back.

<details>
<summary><b>The exact review rules</b></summary>

| Case | Reviewer | Rounds |
|---|---|---|
| Small and easy to undo, such as wording or a tiny fix that a test covers | None. The AI says so and how it checked | |
| Normal work | Reviewer, on the finished work. The plan too when it is big or hard to undo | Up to 2, stop once approved |
| Risky work: money, stored data, login, security, anything public | Reviewer, on the plan and on the finished work | Up to 2 each |
| Round 2 did not approve, or I ask | Second reviewer, always | Up to 3, on the open problems and every fix since |
| The second reviewer can't run today | Its backup model, and the AI must tell me. Not for the strict work below: it stops and asks me | The same 3, together |
| Database, login or security work in a strict project | Second reviewer, from the start, at xhigh effort | Up to 3 |
| Still not approved | Stop and bring it to me | |

- The reviewer only reads. In Claude it has no tools to edit with. In Codex and Hermes that is an instruction, not a lock.
- A strict project is one listed in `strict_projects` in `.ai-workbench/config.json` in your user folder.

Full rules: [Claude](claude/rules/skill-router.md), [Codex](codex/AGENTS-additions.md), [Hermes](hermes/SOUL-additions.md).

</details>

<details>
<summary><b>The automatic checks</b></summary>

| Check | What it does |
|---|---|
| Review check (Claude, Codex and Hermes) | Sends the AI back if a review is missing or said no, and to the second reviewer when round 2 did not approve. In Claude and Hermes, a new review labelled "round 1" gets its own count; in Codex, two separate reviews can still be counted together |
| Rule reminder (Claude) | Gives every open chat the newest reviewer rule |
| Learning check (Claude) | Every 10 replies, saves lessons worth keeping |
| Weekly curator (Claude) | Tidies the memory notes and writes a short report |
| Monthly skill check (Claude) | Tells me which skills changed at their source. Never updates by itself |

</details>

<details>
<summary><b>Which model does which job</b></summary>

| Job | With Claude | With ChatGPT |
|---|---|---|
| Main worker | Opus 5.6, medium | GPT-6.2 Sol, medium |
| Reviewer, and harder work such as debugging, planning and research | Opus 5.6, high | GPT-6.2 Sol, high |
| Second reviewer | Fable 5.2, high | GPT-6.3 Astra, high |
| Second reviewer, if that model is not in your plan | Opus 5.6, xhigh | GPT-6.2 Sol, xhigh |
| Routine emails and documents | Sonnet 5.6, medium | GPT-6.1 Terra, medium |
| Simple file lookups | Haiku 5.5, low | GPT-6 Luna, high |

- The choices are in one file, [`models.json`](models.json). When new models come out, change them there and run `python setup.py` again.
- To switch subscriptions, run `python setup.py --skills --models claude`, `chatgpt` or `both`.
- The Claude choices come from [the benchmark research](research/claude-models-and-effort.md), December 2026. The ChatGPT models follow [OpenAI's model guide](https://developers.openai.com/codex/models); their effort levels are a judgment, not measured here.

</details>

## Messy prompts are fine

I type the way I think, so my requests come out messy. When I say "or something", "maybe" or "etc.", I usually mean I'm not sure yet.

| What I type | What the AI is told to do |
|---|---|
| "Make the page nicer or something" | Say it back in one clear line, look at the page, recommend one thing and why, then wait for my yes |

You don't have to remember commands. These five skills are my own, and they start from normal sentences:

| Say something like | What starts | What it does |
|---|---|---|
| "Maybe something like..." or five requests in one message | [`clear-prompt`](skills/clear-prompt/SKILL.md) | Says the request back in clear words, then stops until I say go. It adds nothing, says so when an idea seems wrong, and helps decide |
| "Are you sure?" "Check it again." | [`full-sweep`](skills/full-sweep/SKILL.md) | Checks every place the answer could be, shows proof, and says what was not covered |
| "I want to add this to the app." "All good on my phone." | [`app-version-cycle`](skills/app-version-cycle/SKILL.md) | Mockup, my yes, build, test, one file and a short phone checklist |
| "Are we done here?" "Can we merge it?" | [`ticket-close-out`](skills/ticket-close-out/SKILL.md) | Done, or exactly what is left and who it waits on |
| "Get the next episode ready." | [`publish-episode`](skills/publish-episode/SKILL.md) | Paste-ready text for each platform, checked against the transcript |

In Claude and Hermes they start by themselves usually, not always. If one doesn't, ask for it by name. This has not been tested in Codex yet.

There are 141 more, made by other people, for code, design, games, writing and research. They are [linked, not copied](skills/README.md), and setup can download most of them from their makers. How many depends on which tools you use.

## What it cannot do

<img src="assets/side-eye.svg" width="120" align="right" alt="Two eyes looking sideways, not convinced.">

It would be strange to ask for blind trust here, so:

- **A review is not a guarantee.** The check reads what the reviewer answered, not whether the answer was right.
- **It can be late.** It runs at the end of a turn, so a commit may already have happened. It can also miss unusual file edits.
- **It can be skipped.** The AI is told to say so with a line that starts with "Review skipped:", or "Not approved:" once two rounds said no. After two tries the check stops asking for the moment, but the change stays open: it shows what is not reviewed, and asks again after my next message until the change is reviewed or skipped with a reason. While the second reviewer is needed, it asks once more after each new message from me that led to a change. Strict work is asked about on every change.
- **The reviewer can share a blind spot.** It is the same model as the worker, in a separate run, so it can miss the same things. If your plan has no second model, that is true for the second reviewer too.
- **Not tested yet:** the review check in a real Codex chat (it passed tests with made-up input), the "when you do this, also use that" rules in Codex or with the original versions of the linked skills, and a real new device. On Mac and Linux, setup and its tests run automatically on GitHub's machines, but nobody has used it there with the real apps yet.

## What is inside

| Path | What it is |
|---|---|
| [`SETUP.md`](SETUP.md) | The full guide, also for a new device |
| [`setup.py`](setup.py) | Asks what you have and puts everything in place |
| [`models.json`](models.json) | Which model does which job |
| [`claude/`](claude), [`codex/`](codex), [`hermes/`](hermes) | Rules, reviewers and checks for each tool |
| [`skills/`](skills/README.md) | My own skills, the readable list and the download list |
| [`research/`](research/claude-models-and-effort.md) | The model and effort report |
| [`tests/`](tests) | Tests for the checks and the setup. They run on Windows, Mac and Linux after every push |

**Not here on purpose:** memory notes, chats, work and app projects, passwords and keys. They belong in a private backup, not on GitHub. Without that backup, a new device gets this general setup but not the history. See [SETUP.md](SETUP.md), step 7.

## License

[MIT](LICENSE) for everything in this repo. The linked skills and agents belong to their makers and keep their own licenses.

<p align="center">
  <img src="assets/asleep.svg" width="120" alt="Two eyes, closed. One opens for a moment to check."><br>
  <sub>Resting. Still watching.</sub>
</p>
