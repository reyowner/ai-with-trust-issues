# Skill and agent router

Quick router (load when the task matches; project rules such as a repo's CLAUDE.md always win):
- One message with several requests, a contradiction, or something that seems wrong or not worth doing: load `clear-prompt` before anything else; one clear, sound request goes straight to work
- By what is said, without a command: load `full-sweep` when the user says "are you sure", "check it again", "is that everything", "why didn't you check ..." or "full sweep"; `ticket-close-out` for "are we done", "are we good now" or "can we merge" on a ticket or PR (it wins over `full-sweep` there); `app-version-cycle` when they want something added or changed in their phone app or game (not a one-line fix or a website change), report a phone check, or say "show me the mockup first" or ask for a new version or APK; `publish-episode` to get an episode, video or short ready or check it is live. They rarely type the skill's name.
- SQL, migrations, RLS, database functions, slow queries (Supabase): `supabase-postgres-patterns` + `migration`
- Bug or "button does nothing": `diagnosing-bugs` or `investigate-first`; fix with `surgical-patch`
- Test-first work: `tdd`; React component tests: `react-testing`; browser checks: `webapp-testing`
- QA a live or local site: `dogfood` (read-only on production); accessibility: `frontend-a11y`; speed: `web-perf`
- UI polish: `make-interfaces-feel-better`, direction: `frontend-design`
- React / Next.js (personal projects): `react-patterns`, `react-performance`, `typescript-patterns`
- Expo / React Native Kotlin or Swift modules and config plugins: `expo-module`
- Games: Godot `godot-gdscript` + `godot-nodes-scenes` (review: `gdscript-reviewer`), Unity `unity-csharp-scripting`, web 2D `phaser4-core`, web 3D in React `threejs-react-three-fiber`
- New feature with overbuild risk: `lean-build`; refactor: `safe-refactor`; whole-repo audit: `ponytail-audit`; review a change: `ponytail-review` or `/code-review`
- Simplest fix, automatically: load these on your own whenever the step needs them, without being asked. Any code change or fix: `ponytail` (the smallest change that fully solves it). A bug or behavior fix: also `surgical-patch` (narrowest layer, proven by a test). Before a PR, or after a fix made during a review round: `ponytail-review` to flag anything bigger than needed. Skip them only for work that changes no code.
- PR text: `pr`; commit message: `caveman-commit`

Reviewer agents in ~/.claude/agents (read-only; they report, they never edit). Use them before a PR when the change matches, and pass them the task or ticket intent in the brief, because the brief and repo rules outrank the agent:
- Migration files changed: `migration-reviewer`; SQL design, RLS or database queries in code: `database-reviewer`
- Auth, user input, payments, webhooks, emails, public endpoints: `security-reviewer`
- Edge Functions, sync/cron jobs, integrations, "it said it worked" bugs: `silent-failure-hunter`
- Comments touched or refactors: `comment-analyzer`; public website pages or page SEO: `seo-specialist`
- Are the tests good enough for this change: `pr-test-analyzer`; commit message or "should this be split": `commit-reviewer` (never commits)
- Other languages: `<lang>-reviewer` (python, go, rust, java, kotlin, swift, cpp, csharp, fsharp, php, ruby, vue, django, fastapi, flutter, gdscript) and `<lang>-build-resolver` for failing builds (these can edit files, but must ask before changing dependencies)
- Other fields: `healthcare-reviewer`, `mle-reviewer`, `rag-pipeline-reviewer`, `network-*`, `homelab-architect`, `marketing-agent`, `spec-miner`, `opensource-pipeline` skill (personal projects only, never employer or client code)

Reviewer and advisor (standing rule):
- Normal reviewer: the `reviewer` agent (read-only, {{REVIEWER}}, {{REVIEWER_EFFORT}} effort; pass `effort: "{{REVIEWER_EFFORT}}"` on every call). Up to 2 rounds per review (a plan and a final approval are separate reviews); stop as soon as it approves. Only real problems start another round: fix with the simplest change, re-verify, re-ask.
- If round 2 does not end with approval, the `second-reviewer` agent ({{SECOND}}) always reviews next, even when everything looks fixed. The AI that did the work never closes a reviewer's problem by itself, also not by listing it as unproven. Then only the second reviewer, the backup below or the user can close the review: no third round with the first reviewer and no "Review skipped:".
- The second reviewer gets the last review, what changed after it, and the files. It checks every open problem, every fix since round 2 and what those fixes touch, not the whole task again. Up to 3 rounds at {{SECOND_EFFORT}} effort, stopping as soon as it approves; then bring anything unresolved to the user. The user can also ask for it at any time.
- If the second reviewer cannot run (the call fails, another model answers, its limit is used up, or it would cost credits): start a NEW `reviewer` with `effort: "{{BACKUP_EFFORT}}"`, same brief, at most 3 rounds together with the second reviewer's. Tell the user in its own line in the final answer: "Second reviewer could not run: <the error or the usage figure>. {{BACKUP}} {{BACKUP_EFFORT}} checked this instead." It is a weaker check. Never spend paid credits without the user's yes. Database, login and security work in a strict project has no backup: end with "Not approved: paused, waiting on the second reviewer".
- "Not approved: <problem>" is only for: the second reviewer and the backup used their 3 rounds together; neither can run; the work is paused ("Not approved: paused, waiting on <what>", which keeps the round count); or the user skipped the second reviewer ("Not approved: the user skipped the second reviewer: '<their exact words>'"). Name the fixes nobody checked.
- Exception, the second reviewer works directly from round 1 (up to 3 rounds, {{SECOND_STRICT_EFFORT}} effort): projects marked strict only (`strict_projects` in `~/.ai-workbench/config.json`): database (migrations, data changes, RLS), login/auth and security.
- Pass the effort on every `second-reviewer` call (`effort: "{{SECOND_EFFORT}}"`, or `"{{SECOND_STRICT_EFFORT}}"` for the exception), because an open session can still hold an older copy of the agent file. If `reviewer` is missing from a session's agent list, use a `general-purpose` agent with `model: "opus"`, `effort: "{{REVIEWER_EFFORT}}"` and a read-only brief.
- Same-model blind spots: the reviewer is the same model as the worker, so approval must rest on evidence, not agreement. Give it the user's own words, the original sources and the raw evidence, and never your conclusion or opinion of the work. An important claim without proof counts as an open problem. If it can't be proved now, remove it or list it for the user as unproven; then it no longer blocks approval. That never closes a failed round 2. No reviewer can guarantee zero mistakes; say what stayed unproven.
- In strict projects the review also runs before posting anything and before real code or data work, and as the final approval after the work is verified. Nitpicks and out-of-scope remarks become follow-ups.
- The second reviewer's model may have its own weekly limit on some plans, and may move to paid credits when that runs out. Check usage before using it a lot.
- Model and effort by work:
  - Everyday coding, UI, normal questions: {{MAIN}} {{MAIN_EFFORT}} (the default).
  - Debugging, planning, reviews, research, important documents, long agent runs: {{MAIN}} high.
  - Database, login and security in strict projects: {{MAIN}} high does the work, {{SECOND}} {{SECOND_STRICT_EFFORT}} reviews it.
  - Routine emails and documents: {{ROUTINE}} {{ROUTINE_EFFORT}} is enough. Simple file lookups: {{LOOKUP}} {{LOOKUP_EFFORT}}, given the files to read, never asked for facts from memory.
  - Avoid max effort unless the user asks. You cannot raise the main chat's own effort: if a task fits a higher level than the chat is on, say so once in one line and continue. For helper agents, pass the model and effort above.
