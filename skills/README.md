# Skills and helper agents

**146 skills and 48 agents.** 5 skills and the two reviewers are my own and are in this repo. The other 141 skills and 46 agents belong to other projects, so they are linked, not copied.

Download them with `python setup.py --skills`. It asks before each project. The links go to the exact version listed, which is the original; my own edits to some of them are only in my private backup.

Setup does not install the engineering plugin's `code-review` and `debug`, because those names can clash with commands or skills you already have. They are linked below.

Not every skill goes to every tool. The Office and PDF skills and a few design ones are set up for Hermes only.

## My own

In Claude and Hermes they usually start by themselves when what you say fits. If one does not, ask for it by name. Not tested in Codex yet.

| Skill | What it is for |
|---|---|
| [`clear-prompt`](clear-prompt/SKILL.md) | make a messy request clear, stop until I say go, push back when it seems wrong, help decide when I sound unsure |
| [`full-sweep`](full-sweep/SKILL.md) | check everything again properly, with proof, when I ask "are you sure?" |
| [`app-version-cycle`](app-version-cycle/SKILL.md) | take an app from an idea or phone feedback to a tested version |
| [`ticket-close-out`](ticket-close-out/SKILL.md) | find out if a task is really done, or exactly what is left |
| [`publish-episode`](publish-episode/SKILL.md) | prepare a podcast episode, video or clip for posting |

## Fixing bugs and changing code safely

| Skill | What it is for |
|---|---|
| [`diagnosing-bugs`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/diagnosing-bugs) | find the cause of a hard bug step by step |
| [`investigate-first`](https://github.com/JuliusBrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7/skills/investigate-first) | look for the cause before editing anything |
| [`surgical-patch`](https://github.com/JuliusBrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7/skills/surgical-patch) | fix a bug in the smallest right place |
| [`safe-refactor`](https://github.com/JuliusBrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7/skills/safe-refactor) | tidy code without changing what it does |
| [`tdd`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/tdd) | write the test first |
| [`verify-and-stop`](https://github.com/JuliusBrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7/skills/verify-and-stop) | prove finished work, change nothing more |
| [`debug`](https://github.com/anthropics/knowledge-work-plugins/tree/2d6f7e22dd25593f0f748010430ef86f19659735/engineering/skills/debug) | find and fix a bug in clear steps |
| [`migration`](https://github.com/JuliusBrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7/skills/migration) | change databases, data or settings with a way back |
| [`codebase-inspection`](https://github.com/NousResearch/hermes-agent/tree/589490d613b2687f13dd3b4419cc05783afb1158/skills/software-development/codebase-inspection) | measure a codebase: size and languages |
| [`codebase-design`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/codebase-design) | design simple, strong modules |
| [`improve-codebase-architecture`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/improve-codebase-architecture) | find and plan structure improvements |
| [`domain-modeling`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/domain-modeling) | agree on the words and decisions of a project |
| [`reverse-engineer-anything`](https://github.com/morluto/rea/tree/3153327d428ee3c324ad132c379f8b5a1ac45a21/.cursor-plugin/skills/reverse-engineer-anything) | take apart apps and files to see how they work |

## Planning and building features

| Skill | What it is for |
|---|---|
| [`lean-build`](https://github.com/JuliusBrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7/skills/lean-build) | build only what is needed |
| [`ponytail`](https://github.com/DietrichGebert/ponytail/tree/c01848810e995f356b91dfcf5d1d24fa8c5dda67/skills/ponytail) | the smallest change that fully works |
| [`prototype`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/prototype) | a quick throwaway version to answer a question |
| [`grilling`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/productivity/grilling) | tough questions about a plan |
| [`grill-me`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/productivity/grill-me) | an interview to sharpen a plan |
| [`grill-with-docs`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/grill-with-docs) | the same, and writes the decisions down |
| [`to-spec`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/to-spec) | turn a chat into a written spec |
| [`to-tickets`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/to-tickets) | split a plan into tickets |
| [`implement`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/implement) | build from a spec or tickets |
| [`implement-spec`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/implement-spec) | build a spec and its tickets |
| [`wayfinder`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/wayfinder) | plan work too big for one session |
| [`triage`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/triage) | sort and move issues |
| [`to-questionnaire`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/productivity/to-questionnaire) | turn a hard decision into questions for someone |
| [`loop-me`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/in-progress/loop-me) | interview about workflows to build |
| [`ask-matt`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/ask-matt) | pick the right skill of its collection |
| [`system-design`](https://github.com/anthropics/knowledge-work-plugins/tree/2d6f7e22dd25593f0f748010430ef86f19659735/engineering/skills/system-design) | design a system or service |
| [`architecture`](https://github.com/anthropics/knowledge-work-plugins/tree/2d6f7e22dd25593f0f748010430ef86f19659735/engineering/skills/architecture) | write down a technical decision and why |
| [`setup-matt-pocock-skills`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/setup-matt-pocock-skills) | set up a project for that collection |

## Reviewing code

| Skill | What it is for |
|---|---|
| [`code-review`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/code-review) and [`code-review`](https://github.com/anthropics/knowledge-work-plugins/tree/2d6f7e22dd25593f0f748010430ef86f19659735/engineering/skills/code-review) | review changes since a chosen point |
| [`ponytail-review`](https://github.com/DietrichGebert/ponytail/tree/c01848810e995f356b91dfcf5d1d24fa8c5dda67/skills/ponytail-review) | is it right, safe and no bigger than needed |
| [`ponytail-audit`](https://github.com/DietrichGebert/ponytail/tree/c01848810e995f356b91dfcf5d1d24fa8c5dda67/skills/ponytail-audit) | quality check of a whole project |
| [`tech-debt`](https://github.com/anthropics/knowledge-work-plugins/tree/2d6f7e22dd25593f0f748010430ef86f19659735/engineering/skills/tech-debt) | find and rank old problems in the code |
| [`ponytail-debt`](https://github.com/DietrichGebert/ponytail/tree/c01848810e995f356b91dfcf5d1d24fa8c5dda67/skills/ponytail-debt) | list the shortcuts left in the code |
| [`ponytail-help`](https://github.com/DietrichGebert/ponytail/tree/c01848810e995f356b91dfcf5d1d24fa8c5dda67/skills/ponytail-help) | quick reference |
| [`ponytail-gain`](https://github.com/DietrichGebert/ponytail/tree/c01848810e995f356b91dfcf5d1d24fa8c5dda67/skills/ponytail-gain) | show its measured savings |

## React, TypeScript and web apps

| Skill | What it is for |
|---|---|
| [`react-patterns`](https://github.com/affaan-m/ECC/tree/88e768f5966094ce7ee163d205ce61c0a566ae31/skills/react-patterns) | good React structure |
| [`react-performance`](https://github.com/affaan-m/ECC/tree/88e768f5966094ce7ee163d205ce61c0a566ae31/skills/react-performance) | make React and Next.js faster |
| [`react-testing`](https://github.com/affaan-m/ECC/tree/88e768f5966094ce7ee163d205ce61c0a566ae31/skills/react-testing) | test React components |
| [`typescript-patterns`](https://github.com/affaan-m/ECC/tree/88e768f5966094ce7ee163d205ce61c0a566ae31/skills/typescript-patterns) | strict, safe TypeScript |
| [`supabase-postgres-patterns`](https://github.com/affaan-m/ECC/tree/88e768f5966094ce7ee163d205ce61c0a566ae31/skills/postgres-patterns) | tables, access rules and queries in Supabase |
| [`testing-strategy`](https://github.com/anthropics/knowledge-work-plugins/tree/2d6f7e22dd25593f0f748010430ef86f19659735/engineering/skills/testing-strategy) | decide what to test and how |
| [`webapp-testing`](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/webapp-testing) | test a web app in a real browser |
| [`dogfood`](https://github.com/NousResearch/hermes-agent/tree/589490d613b2687f13dd3b4419cc05783afb1158/skills/software-development/dogfood) | use a web app like a tester and report bugs |
| [`web-perf`](https://github.com/cloudflare/skills/tree/632f781b4a1f889050af7dbf70e83375135ba1ad/skills/web-perf) | measure and improve page speed |
| [`frontend-a11y`](https://github.com/affaan-m/ECC/tree/88e768f5966094ce7ee163d205ce61c0a566ae31/skills/frontend-a11y) | make pages usable for everyone |
| [`setup-ts-deep-modules`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/in-progress/setup-ts-deep-modules) | enforce module borders in TypeScript |
| [`migrate-to-shoehorn`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/misc/migrate-to-shoehorn) | safer test data in TypeScript |

## Design

| Skill | What it is for |
|---|---|
| [`frontend-design`](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/frontend-design) | choose a distinctive look |
| [`make-interfaces-feel-better`](https://github.com/affaan-m/ECC/tree/88e768f5966094ce7ee163d205ce61c0a566ae31/skills/make-interfaces-feel-better) | small details that make a screen feel polished |
| [`ui-ux-pro-max`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/6ee57c6a2942d0ab868b022229f5a20c306e9f9a/.claude/skills/ui-ux-pro-max) | large UI and UX reference |
| [`ui-styling`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/6ee57c6a2942d0ab868b022229f5a20c306e9f9a/cli/assets/skills/ui-styling) | components and styling |
| [`design-system`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/6ee57c6a2942d0ab868b022229f5a20c306e9f9a/.claude/skills/design-system) | design tokens and component rules |
| [`design`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/6ee57c6a2942d0ab868b022229f5a20c306e9f9a/cli/assets/skills/design) | brand, logo and UI design |
| [`design-md`](https://github.com/NousResearch/hermes-agent/tree/589490d613b2687f13dd3b4419cc05783afb1158/optional-skills/creative/design-md) | write a DESIGN.md file |
| [`brand`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/6ee57c6a2942d0ab868b022229f5a20c306e9f9a/.claude/skills/brand) | brand voice and look |
| [`brand-guidelines`](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/brand-guidelines) | Anthropic brand colours |
| [`banner-design`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/6ee57c6a2942d0ab868b022229f5a20c306e9f9a/.claude/skills/banner-design) | banners for social, ads and web |
| [`slides`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/6ee57c6a2942d0ab868b022229f5a20c306e9f9a/.claude/skills/slides) | HTML presentations |
| [`popular-web-designs`](https://github.com/NousResearch/hermes-agent/tree/589490d613b2687f13dd3b4419cc05783afb1158/skills/creative/popular-web-designs) | styles of well-known sites |
| [`canvas-design`](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/canvas-design) | posters and art as PNG or PDF |
| [`algorithmic-art`](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/algorithmic-art) | art made with code |
| [`theme-factory`](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/theme-factory) | ready themes for documents and pages |
| [`web-artifacts-builder`](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/web-artifacts-builder) | larger interactive pages in Claude |
| [`architecture-diagram`](https://github.com/NousResearch/hermes-agent/tree/589490d613b2687f13dd3b4419cc05783afb1158/skills/creative/architecture-diagram) | system diagrams as HTML |
| [`slack-gif-creator`](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/slack-gif-creator) | small GIFs for Slack |

## Games and mobile

| Skill | What it is for |
|---|---|
| [`godot-gdscript`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/2edd54a2af7234030770e862b155057df79988be/skills/godot/godot-gdscript) | write GDScript for Godot 4 |
| [`godot-nodes-scenes`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/2edd54a2af7234030770e862b155057df79988be/skills/godot/godot-nodes-scenes) | build scenes in Godot 4 |
| [`unity-csharp-scripting`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/2edd54a2af7234030770e862b155057df79988be/skills/unity/unity-csharp-scripting) | write C# for Unity |
| [`phaser4-core`](https://github.com/phaserjs/skills/tree/85bc9b89dbc6d879ec93c51bfcfe10bb20121b8d/skills/phaser4-core) | 2D browser games with Phaser 4 |
| [`threejs-react-three-fiber`](https://github.com/CloudAI-X/threejs-skills/tree/9dd1234d3a3bbc23be6d0d46bce63c2962b940c6/skills/threejs-react-three-fiber) | 3D in React |
| [`expo-module`](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/expo-module) | native code for Expo and React Native apps |

## Cloudflare and AI apps

| Skill | What it is for |
|---|---|
| [`cloudflare`](https://github.com/cloudflare/skills/tree/632f781b4a1f889050af7dbf70e83375135ba1ad/skills/cloudflare) | the whole Cloudflare platform |
| [`wrangler`](https://github.com/cloudflare/skills/tree/632f781b4a1f889050af7dbf70e83375135ba1ad/skills/wrangler) | the Cloudflare command line |
| [`workers-best-practices`](https://github.com/cloudflare/skills/tree/632f781b4a1f889050af7dbf70e83375135ba1ad/skills/workers-best-practices) | good Cloudflare Workers code |
| [`durable-objects`](https://github.com/cloudflare/skills/tree/632f781b4a1f889050af7dbf70e83375135ba1ad/skills/durable-objects) | apps that share live state |
| [`agents-sdk`](https://github.com/cloudflare/skills/tree/632f781b4a1f889050af7dbf70e83375135ba1ad/skills/agents-sdk) | AI agents on Cloudflare |
| [`cloudflare-email-service`](https://github.com/cloudflare/skills/tree/632f781b4a1f889050af7dbf70e83375135ba1ad/skills/cloudflare-email-service) | send and receive email |
| [`cloudflare-one`](https://github.com/cloudflare/skills/tree/632f781b4a1f889050af7dbf70e83375135ba1ad/skills/cloudflare-one) | secure company access |
| [`cloudflare-one-migrations`](https://github.com/cloudflare/skills/tree/632f781b4a1f889050af7dbf70e83375135ba1ad/skills/cloudflare-one-migrations) | move to Cloudflare One |
| [`sandbox-sdk`](https://github.com/cloudflare/skills/tree/22a32f5f10eedd4428b26597406804ddf43b747d/skills/sandbox-sdk) | run code safely in a sandbox (older version) |
| [`turnstile-spin`](https://github.com/cloudflare/skills/tree/632f781b4a1f889050af7dbf70e83375135ba1ad/skills/turnstile-spin) | add a bot check to forms |
| [`claude-api`](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/claude-api) | build with the Claude API |
| [`mcp-builder`](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/mcp-builder) | build MCP servers |

## GitHub and project upkeep

| Skill | What it is for |
|---|---|
| [`github`](https://github.com/NousResearch/hermes-agent/tree/589490d613b2687f13dd3b4419cc05783afb1158/skills/software-development/github) | pull requests, issues and repos |
| [`pr`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/pr) | write a pull request text |
| [`caveman-commit`](https://github.com/JuliusBrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7/skills/caveman-commit) | write a short commit message |
| [`caveman-review`](https://github.com/JuliusBrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7/skills/caveman-review) | one-line review findings |
| [`git-guardrails-claude-code`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/misc/git-guardrails-claude-code) | block dangerous git commands |
| [`opensource-pipeline`](https://github.com/affaan-m/ECC/tree/88e768f5966094ce7ee163d205ce61c0a566ae31/skills/opensource-pipeline) | prepare a private project for release |
| [`setup-pre-commit`](https://github.com/mattpocock/skills/tree/321658273cb1d20b76026717d027d505790106d4/skills/misc/setup-pre-commit) | check code before each commit (older version) |
| [`deploy-checklist`](https://github.com/anthropics/knowledge-work-plugins/tree/2d6f7e22dd25593f0f748010430ef86f19659735/engineering/skills/deploy-checklist) | checks before a release |
| [`incident-response`](https://github.com/anthropics/knowledge-work-plugins/tree/2d6f7e22dd25593f0f748010430ef86f19659735/engineering/skills/incident-response) | handle an outage and write it up |
| [`standup`](https://github.com/anthropics/knowledge-work-plugins/tree/2d6f7e22dd25593f0f748010430ef86f19659735/engineering/skills/standup) | short update from recent work |
| [`wizard`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/wizard) | a script that walks a person through steps |

## Writing, research and documents

| Skill | What it is for |
|---|---|
| [`research`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/research) | answer a question from good sources |
| [`grounded-citations`](https://github.com/NousResearch/hermes-agent/tree/589490d613b2687f13dd3b4419cc05783afb1158/skills/research/grounded-citations) | back up claims with sources |
| [`humanizer`](https://github.com/NousResearch/hermes-agent/tree/589490d613b2687f13dd3b4419cc05783afb1158/skills/creative/humanizer) | make text sound natural |
| [`documentation`](https://github.com/anthropics/knowledge-work-plugins/tree/2d6f7e22dd25593f0f748010430ef86f19659735/engineering/skills/documentation) | write guides and technical docs |
| [`doc-coauthoring`](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/doc-coauthoring) | write a document together |
| [`internal-comms`](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/internal-comms) | company updates |
| [`document-to-action-items`](https://github.com/NousResearch/hermes-agent/tree/589490d613b2687f13dd3b4419cc05783afb1158/skills/productivity/document-to-action-items) | find duties and deadlines in a document |
| [`meeting-action-items`](https://github.com/NousResearch/hermes-agent/tree/589490d613b2687f13dd3b4419cc05783afb1158/skills/productivity/meeting-action-items) | turn meeting notes into tasks |
| [`email-inbox-triage`](https://github.com/NousResearch/hermes-agent/tree/589490d613b2687f13dd3b4419cc05783afb1158/skills/email/email-inbox-triage) | sort an inbox and draft replies |
| [`weekly-review-planning`](https://github.com/NousResearch/hermes-agent/tree/589490d613b2687f13dd3b4419cc05783afb1158/skills/productivity/weekly-review-planning) | weekly review and plan |
| [`llm-wiki`](https://github.com/NousResearch/hermes-agent/tree/589490d613b2687f13dd3b4419cc05783afb1158/optional-skills/research/llm-wiki) | a linked set of notes |
| [`blocked-page-recovery`](https://github.com/NousResearch/hermes-agent/tree/589490d613b2687f13dd3b4419cc05783afb1158/skills/web/blocked-page-recovery) | what to do when a page will not load |
| [`writing-fragments`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/in-progress/writing-fragments) | collect raw ideas |
| [`writing-beats`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/in-progress/writing-beats) | order ideas into a story |
| [`writing-shape`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/in-progress/writing-shape) | turn material into an article |
| [`docx`](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/docx) | Word documents |
| [`pdf`](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/pdf) and [`pdf`](https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/pdf) | PDF files |
| [`pptx`](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/pptx) | PowerPoint files |
| [`xlsx`](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/xlsx) | Excel files |

## Working with AI

| Skill | What it is for |
|---|---|
| [`find-skills`](https://github.com/vercel-labs/skills/tree/cf40f6eb937e8ec9212250622e95d59b276f6802/skills/find-skills) | find more skills |
| [`skill-creator`](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/skill-creator) | make and test a skill |
| [`writing-for-agents`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/productivity/writing-for-agents) | write rules and skills for AI |
| [`handoff`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/productivity/handoff) | pass a chat to another agent |
| [`claude-handoff`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/in-progress/claude-handoff) | continue in a fresh background agent |
| [`retro`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/retro) | look back on a session |
| [`teach`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/productivity/teach) | learn a topic step by step |
| [`wait-what`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/productivity/wait-what) | ask for a clearer explanation |
| [`academy-guide`](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/academy-guide) | point to Claude courses |
| [`discernment-nudge`](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/discernment-nudge) | remind the user to check AI answers |
| [`scaffold-exercises`](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/misc/scaffold-exercises) | make course exercises |
| [`caveman`](https://github.com/JuliusBrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7/skills/caveman) | very short answers |
| [`ultracave`](https://github.com/JuliusBrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7/skills/ultracave) | the shortest answers |
| [`megacave`](https://github.com/JuliusBrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7/skills/megacave) | answers in Classical Chinese |
| [`cavecrew`](https://github.com/JuliusBrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7/skills/cavecrew) | when to use its helper agents |
| [`caveman-help`](https://github.com/JuliusBrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7/skills/caveman-help) | quick reference |
| [`caveman-compress`](https://github.com/JuliusBrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7/skills/caveman-compress) | shorten a memory file |
| [`caveman-stats`](https://github.com/JuliusBrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7/skills/caveman-stats) | show token use |
| [`caveman-explore`](https://github.com/JuliusBrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7/skills/caveman-explore) | find code in a project |
| [`caveman-learn`](https://github.com/JuliusBrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7/skills/caveman-learn) | act on its savings report |
| [`caveman-setup`](https://github.com/JuliusBrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7/skills/caveman-setup) | connect a project to its cloud |
| [`caveman-discover`](https://github.com/JuliusBrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7/skills/caveman-discover) | label AI workflows for its cloud |
| [`caveman-manage`](https://github.com/JuliusBrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7/skills/caveman-manage) | its cloud experiments |
| [`caveman-optimize`](https://github.com/JuliusBrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7/skills/caveman-optimize) | its cloud cost ideas |
| [`caveman-evidence-review`](https://github.com/JuliusBrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7/skills/caveman-evidence-review) | read its cloud reports |

## Helper agents

Read-only reviewers check work and never edit. The ones ending in `-build-resolver` fix failing builds.

[`bengali-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/bengali-reviewer.md), [`comment-analyzer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/comment-analyzer.md), [`commit-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/commit-reviewer.md), [`cpp-build-resolver`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/cpp-build-resolver.md), [`cpp-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/cpp-reviewer.md), [`csharp-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/csharp-reviewer.md), [`dart-build-resolver`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/dart-build-resolver.md), [`database-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/database-reviewer.md), [`django-build-resolver`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/django-build-resolver.md), [`django-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/django-reviewer.md), [`fastapi-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/fastapi-reviewer.md), [`flutter-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/flutter-reviewer.md), [`fsharp-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/fsharp-reviewer.md), [`gdscript-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/gdscript-reviewer.md), [`go-build-resolver`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/go-build-resolver.md), [`go-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/go-reviewer.md), [`harmonyos-app-resolver`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/harmonyos-app-resolver.md), [`healthcare-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/healthcare-reviewer.md), [`homelab-architect`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/homelab-architect.md), [`java-build-resolver`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/java-build-resolver.md), [`java-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/java-reviewer.md), [`kotlin-build-resolver`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/kotlin-build-resolver.md), [`kotlin-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/kotlin-reviewer.md), [`marketing-agent`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/marketing-agent.md), [`mle-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/mle-reviewer.md), [`network-architect`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/network-architect.md), [`network-config-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/network-config-reviewer.md), [`network-troubleshooter`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/network-troubleshooter.md), [`opensource-forker`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/opensource-forker.md), [`opensource-packager`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/opensource-packager.md), [`opensource-sanitizer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/opensource-sanitizer.md), [`php-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/php-reviewer.md), [`pr-test-analyzer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/pr-test-analyzer.md), [`python-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/python-reviewer.md), [`pytorch-build-resolver`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/pytorch-build-resolver.md), [`rag-pipeline-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/rag-pipeline-reviewer.md), [`ruby-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/ruby-reviewer.md), [`rust-build-resolver`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/rust-build-resolver.md), [`rust-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/rust-reviewer.md), [`security-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/security-reviewer.md), [`seo-specialist`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/seo-specialist.md), [`silent-failure-hunter`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/silent-failure-hunter.md), [`spec-miner`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/spec-miner.md), [`swift-build-resolver`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/swift-build-resolver.md), [`swift-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/swift-reviewer.md), [`vue-reviewer`](https://github.com/affaan-m/ECC/blob/88e768f5966094ce7ee163d205ce61c0a566ae31/agents/vue-reviewer.md).

The rules also name `migration-reviewer`, whose source is unknown. Without the private backup, use `database-reviewer` instead.
