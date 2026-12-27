# Default to Opus 5.6, escalate sparingly

**Use Opus 5.6 for most work: medium effort for everyday coding, high effort when mistakes are costly.** It leads or ties the other current Claude models on most tests, and at the same effort level it costs far less per task than Fable 5.2. Use Sonnet 5.6 for small, clearly defined jobs and routine writing, and Haiku 5.5 for simple lookups. Keep Fable 5.2 as a second viewpoint at high effort, not as the default. The current review rule is sound. The one change the evidence points to is running the Opus reviewer at high instead of xhigh, and even that rests on a single test. Fable at xhigh for risky work and the number of rounds are cautious choices that no source proves or disproves. No source tested Fable 5.2 against Opus 5.6 as reviewers on the same work, or tested any current model on Supabase migrations or row-level security. For that work, real access tests and a local migration run are stronger proof than any choice of reviewer. Opus 5.6 and Sonnet 5.6 are only five days old (released 2026-12-21), so these results may still move.

## Opus 5.6 leads most tests, but many gaps are ties

How to read the table:

- **Ties.** Percentage gaps under about 2 points are ties. Elo scores (rankings from head-to-head comparisons) use a different scale, so there I compare the published error ranges.
- **Effort.** Most headline scores were run at max effort, which is slower and dearer than normal use. The second table shows everyday settings.
- **Sources.** "AA" is Artificial Analysis, an independent tester. Anthropic quotes some outside tests in its own documents. Those get one row and are not counted as extra confirmation.
- **Blanks.** "n/r" means no result was found.

| Benchmark (what it tests) | Fable 5.2 | Opus 5.6 | Sonnet 5.6 | Haiku 5.5 | Best | Effort | Source |
|---|---|---|---|---|---|---|---|
| **Overall** | | | | | | | |
| AA Intelligence Index v5.1 | 61.9 | 65.2 | 59.3 | 34.2 | Opus | max | [AA](https://artificialanalysis.ai/models/claude-opus-5-6) |
| Epoch Capabilities Index | 172.1 | 174.7 | 168.9 | 160.1 | Tie, top three (ranges overlap) | mixed | [Epoch](https://epoch.ai/data/eci_scores.csv) |
| Vals Index | 70.4 | 70.0 | 68.3 | 57.2 | Tie, top three | high; Haiku max | [Vals](https://vals.ai/models/anthropic_claude-opus-5-6) |
| **Coding and terminal** | | | | | | | |
| FrontierCode 2.0 (AA's own run in brackets) | 50.2 (47.6) | 57.6 (53.2) | 52.1 (51.1) | n/r (29.9) | Opus | xhigh | [Anthropic system card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf), [AA](https://artificialanalysis.ai/models/claude-opus-5-6) |
| Terminal-Bench 4.1 (AA; Vals in brackets) | 68.0 (62.1; 66.2) | 73.0 (73.7; 67.2) | 67.9 (62.6; 62.6) | n/r (34.3; 35.9) | Opus; tie on Vals | max; Vals ran Fable at high | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf), [AA](https://artificialanalysis.ai/models/claude-fable-5-2), [Vals](https://vals.ai/models/anthropic_claude-fable-5-2) |
| CursorBench 4.1 | 61.3 | 63.9 | 58.9 | n/r | Opus, narrowly | max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf) |
| AA Coding Agent Index (in Claude Code) | 56 (58 at high and xhigh; second-hand, from [AI Weekly](https://aiweekly.co/alerts/claude-fable-52-opus-55-tie-for-top-of-coding-agent-index)) | 60 | 57 | n/r | Opus, narrowly | max | [AA](https://artificialanalysis.ai/articles/claude-opus-5-6-and-sonnet-5-6) |
| ProgramBench, long coding, default setup | 85.6 | 78.6 | 80.5 | 82.0 | Fable | max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf), [Haiku card](https://assets.claude.com/e1080d6bf5ae2018ea3c2f414064be03232f5be5.pdf) |
| ProgramBench, model shown its remaining space | 91.6 | 95.4 | 92.6 | n/r | Opus | max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf) |
| ProgramBench, Vals scoring (not comparable with the rows above) | 19.0 | 22.0 | 17.0 | 2.5 | Within error, top three | max; Fable high | [Vals](https://vals.ai/models/anthropic_claude-opus-5-6) |
| SWE-bench Multimodal (Anthropic's run in brackets) | 62.3 (74.1) | 61.7 | 50.0 | 44.0 (30.7) | Tie, Fable and Opus | Vals: max, Fable high; Anthropic: max | [Vals](https://vals.ai/models/anthropic_claude-fable-5-2), [Fable card](https://assets.claude.com/27d60918d218125e7504bc7354c4b4626ec56b11.pdf), [Haiku card](https://assets.claude.com/e1080d6bf5ae2018ea3c2f414064be03232f5be5.pdf) |
| SWE-bench Pro (disputed test) | 93.0 | n/r | n/r | 64.8 | Fable of two | max | [Fable card](https://assets.claude.com/27d60918d218125e7504bc7354c4b4626ec56b11.pdf), [Haiku card](https://assets.claude.com/e1080d6bf5ae2018ea3c2f414064be03232f5be5.pdf) |
| SWE-bench Multilingual (disputed test) | 96.6 | n/r | n/r | 83.7 | Fable of two | max | [Fable card](https://assets.claude.com/27d60918d218125e7504bc7354c4b4626ec56b11.pdf), [Haiku card](https://assets.claude.com/e1080d6bf5ae2018ea3c2f414064be03232f5be5.pdf) |
| FrontierSWE v2 | 69.9 | n/r | n/r | 43.8 | Fable of two | max | [Fable card](https://assets.claude.com/27d60918d218125e7504bc7354c4b4626ec56b11.pdf), [Haiku card](https://assets.claude.com/e1080d6bf5ae2018ea3c2f414064be03232f5be5.pdf) |
| Code Migration v1.1 (moving code, not databases) | 83.3 | 85.7 | 84.5 | 52.4 | Tie, top three | high; Haiku max | [Vals article](https://www.vals.ai/research/claude-opus-sonnet-5-6-evaluation), [Vals Fable page](https://vals.ai/models/anthropic_claude-fable-5-2) |
| Vibe Code Bench v1.1.1 (building apps) | 83.5 | 80.5 | 83.3 | 76.6 | Within error, top three | Fable high, Haiku max, others unclear | [Vals](https://vals.ai/models/anthropic_claude-sonnet-5-6) |
| Arena WebDev (people's preference, Elo-style) | 1,815 | 1,853 | n/r | n/r | Opus; no error range seen | Fable xhigh, Opus high | [Arena](https://arena.ai/leaderboard/code/webdev) |
| **Code review and security** | | | | | | | |
| CodeRabbit, share of known issues found | n/r | 75.5 | 70.3 | n/r | Opus | high | [CodeRabbit](https://www.coderabbit.ai/blog/claude-opus-sonnet-5-6-code-review) |
| Kodus, share of 250 bugs found (different test) | 45.2 | n/r | n/r | n/r | Only one current model | not stated | [Kodus](https://kodus.io/en/best-llms-for-code-review/) |
| CVE Rediscovery (finding known security holes, safeguards off) | 91.0 (run on Mythos 5.2, which Anthropic says has the same capabilities) | 91.2 | 85.6 | n/r | Tie, Opus and Fable | max | [Anthropic launch post](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6) |
| CyberOffense | n/r | 87.9 | 76.3 | n/r | Opus of two | max | [Vals](https://vals.ai/models/anthropic_claude-opus-5-6) |
| Gray Swan hijack attacks, 15 tries (lower is better) | 7.2 | 4.1 | 2.5 | 5.3 | Tie, Sonnet and Opus | not stated | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf) |
| Hijack attacks while coding, no safeguards (lower is better) | 8.6 | 1.9 | 6.3 | 6.5 | Opus | medium | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf) |
| Hijack attacks while using tools, no safeguards (lower is better) | 2.9 | 0.3 | 7.2 | 3.5 | Opus | medium | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf) |
| Hijack attacks while browsing, no safeguards (lower is better) | 10.3 | 1.9 | 10.8 | 6.0 | Opus | medium | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf) |
| **Agents, automation and computer use** | | | | | | | |
| AutomationBench 1.5 (business workflows) | 45 | 63 | 50 | n/r | Opus | max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf), [Zapier](https://zapier.com/benchmarks/claude-opus5_6-report) |
| AutomationBench-AA (different scoring) | 81.3 | 91.8 | 83.4 | 45.9 | Opus | max | [AA](https://artificialanalysis.ai/models/claude-opus-5-6) |
| Remote Labor Index (whole freelance jobs) | 41.3 | 52.9 | n/r | n/r | Opus, but efforts differ | Fable high, Opus max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf) |
| Agent Arena (real user sessions) | 1,448 | 1,367 | 1,344 | 1,111 | Fable, but efforts differ | Fable and Sonnet max, Opus and Haiku high | [Arena](https://arena.ai/leaderboard/agent) |
| Enterprise Atlas | 12.7 | 20.6 | n/r | n/r | Within error | max | [Scale](https://labs.scale.com/leaderboard) |
| OSWorld 2.1, partial credit (computer use) | 89.6 | 89.9 | 89.1 | 72.4 | Tie, top three | max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf), [Haiku card](https://assets.claude.com/e1080d6bf5ae2018ea3c2f414064be03232f5be5.pdf) |
| OSWorld 2.1, strict pass | 56.3 | 57.6 | 56.1 | n/r | Tie, top three | max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf) |
| CUA-bench Work (computer use) | n/r | 45.0 | 42.1 | n/r | Within error | max | [Vals](https://vals.ai/models/anthropic_claude-opus-5-6) |
| **Knowledge work and documents** | | | | | | | |
| GDPval-AA v2.1 (office tasks, Elo) | 1833 | 1769 | 1804 | 1632 | Tie, Fable and Sonnet | max | [AA](https://artificialanalysis.ai/evaluations/gdpval-aa) |
| AA-Briefcase (professional work, Elo) | 1778 | 1757 | 1731 | 1567 | Fable, ranges just touch Opus | max | [AA](https://artificialanalysis.ai/models/claude-fable-5-2) |
| GDP.pdf (document tasks) | 43.6 | 42.0 | 39.2 | 35.8 | Tie, Fable and Opus | max | [AA](https://artificialanalysis.ai/models/claude-fable-5-2) |
| OfficeQA / OfficeQA Pro | 83.4 / 72.9 | n/r | n/r | 73.5 / 60.3 | Fable of two | max | [Fable card](https://assets.claude.com/27d60918d218125e7504bc7354c4b4626ec56b11.pdf), [Haiku card](https://assets.claude.com/e1080d6bf5ae2018ea3c2f414064be03232f5be5.pdf) |
| Finance Agent v2.1 | 69.5 | 67.9 | 65.0 | 65.4 | Tie, Fable and Opus | Fable high, Haiku max, others unclear | [Vals](https://vals.ai/models/anthropic_claude-fable-5-2) |
| Tax Agent Bench | 32.1 | 38.3 | 31.0 | 31.9 | Opus, close to error | Fable high, Haiku max, others unclear | [Vals](https://vals.ai/models/anthropic_claude-opus-5-6) |
| Legal Research Bench v2 | 50.5 | 58.7 | 51.9 | 49.0 | Opus, close to error | Fable high, Haiku max, others unclear | [Vals](https://vals.ai/models/anthropic_claude-opus-5-6) |
| Harvey LAB 2.0 (legal, Elo) | 2132 | 2219 | 2109 | n/r | Opus | max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf) |
| **Research and facts** | | | | | | | |
| WANDR (web research) | 73.9 | 76.0 | 69.3 | n/r | Opus, barely | max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf) |
| DRACO (deep research) | 87.7 | n/r | n/r | 81.5 | Fable of two | max | [Fable card](https://assets.claude.com/27d60918d218125e7504bc7354c4b4626ec56b11.pdf), [Haiku card](https://assets.claude.com/e1080d6bf5ae2018ea3c2f414064be03232f5be5.pdf) |
| SimpleQA Verified (facts from memory) | 94 | 89 | 72 | 24 | Fable | max | [Epoch](https://epoch.ai/models/claude-fable-5-2) |
| AA-Omniscience, accuracy | 79.1 | 76.2 | 71.6 | 34.7 | Fable | max | [AA](https://artificialanalysis.ai/evaluations/omniscience) |
| AA-Omniscience, wrong guess when it did not know (lower is better) | 59.3 | 31.0 | 34.6 | 34.2 | Opus | max | [AA](https://artificialanalysis.ai/evaluations/omniscience) |
| MLCR-AA (long medical documents) | 43.9 | 58.9 | 47.8 | 35.0 | Opus | max | [AA](https://artificialanalysis.ai/models/claude-opus-5-6) |
| **Reasoning, maths and science** | | | | | | | |
| HLE-Diamond, no tools (AA in brackets) | 79.3 (80.2) | 78.5 (75.9) | 69.3 (65.7) | n/r (29.6) | Disputed: tie, or Fable on AA | max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf), [AA](https://artificialanalysis.ai/models/claude-fable-5-2) |
| HLE-Diamond, with tools | 88.3 | 90.2 | 84.3 | n/r | Tie, Opus and Fable | max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf) |
| HLE, original, no tools / tools | 73.2 / 74.2 | n/r | n/r | 45.9 / 57.4 | Fable of two | max | [Fable card](https://assets.claude.com/27d60918d218125e7504bc7354c4b4626ec56b11.pdf), [Haiku card](https://assets.claude.com/e1080d6bf5ae2018ea3c2f414064be03232f5be5.pdf) |
| ARC-AGI-2 (new puzzles) | 92.5 | 95.4 | 91.3 | 61.3 | Opus; near the ceiling | max; Haiku is its best run | [ARC Prize](https://arcprize.org/leaderboard) |
| ARC-AGI-3 Standard | 81.2 | 86.6 | 70.7 | 0.5 | Opus | xhigh; Haiku is its best run | [ARC Prize](https://arcprize.org/results/anthropic-claude-opus-5-6) |
| ArXivMath, no tools / tools | 81.1 / 84.2 | 92.9 / 96.4 | 86.7 / 93.9 | n/r | Opus | max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf) |
| ProofBench v1.1 | 100 | n/r | n/r | 89 | Fable of two | Fable and Haiku max | [Vals](https://vals.ai/models/anthropic_claude-fable-5-2) |
| CritPt v2 hard (physics) | 76.5 | 70.5 | 66.0 | 43.5 | Fable | max | [AA](https://artificialanalysis.ai/models/claude-fable-5-2) |
| FrontierPhysics | 32.9 | 34.4 | 27.0 | 5.9 | Tie, Opus and Fable | max | [AA](https://artificialanalysis.ai/models/claude-opus-5-6) |
| Terminal-Bench-Science (AA; Vals in brackets) | 74.6 (74.8; 60.0) | 79.3 (80.0; 71.4) | 74.9 (71.0; 55.7) | n/r (20.0; 11.4) | Opus, close to error | max; Vals ran Fable at high | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf), [AA](https://artificialanalysis.ai/models/claude-sonnet-5-6), [Vals](https://vals.ai/models/anthropic_claude-sonnet-5-6) |
| STEM Professor Bench (Anthropic internal) | 44.4 | 76.6 | 65.5 | n/r | Opus | max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf) |
| Materials science (Anthropic internal) | 54.1 | 56.6 | 45.5 | n/r | Opus, narrowly | max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf) |
| BioMysteryBench | 83.7 | 74.4 | 79.6 | 70.4 | Fable; within error of Sonnet | max; Fable high | [Vals](https://vals.ai/models/anthropic_claude-fable-5-2) |
| **Vision, design files and robotics** | | | | | | | |
| Chartography, no tools (reading charts) | 73.4 | 77.8 | 78.2 | 46.4 | Tie, Sonnet and Opus | max; Haiku not stated | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf), [Haiku launch](https://www.anthropic.com/claude-haiku-5-5) |
| Chartography, with tools | 91.6 | 92.0 | 89.4 | n/r | Tie, Opus and Fable | max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf) |
| BenchCAD 2.1, tools / no tools | 83.5 / 75.4 | 91.4 / 89.5 | 82.0 / 64.5 | n/r | Opus | max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf) |
| ERQA (physical-world reasoning) | 83.5 | 89.3 | 84.8 | n/r | Opus | max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf) |
| RoboDojo Sim | 64.9 | 82.2 | 59.6 | n/r | Opus | max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf) |
| **Health and languages** | | | | | | | |
| HealthBench Professional, length-adjusted | 67.7 | 73.9 | 73.6 | 64.8 (AA: 58.4) | Tie, Opus and Sonnet | max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf), [Haiku card](https://assets.claude.com/e1080d6bf5ae2018ea3c2f414064be03232f5be5.pdf) |
| HealthBench, length-adjusted | 59.6 | 64.1 | 62.7 | n/r | Tie, Opus and Sonnet | max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf) |
| PhysicianBench (clinical records) | 65.4 | 57.8 | 53.9 | 43.0 | Fable | max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf), [Haiku card](https://assets.claude.com/e1080d6bf5ae2018ea3c2f414064be03232f5be5.pdf) |
| GMMLU (42 languages) | 96.0 | 95.1 | 93.6 | n/r | Tie, Fable and Opus | max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf) |
| MILU (11 Indian languages) | 94.1 | 94.1 | 93.2 | n/r | Tie, top three | max | [System card](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf) |

I left out tests with a score for only one current model, except the Kodus review test, and tests where the top models all score near 100%. Anthropic dropped SWE-bench from its December report because of [contamination and memorization](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf), so those rows deserve little weight.

**Where sources disagree.** Outside testers mostly confirm the order but often report lower scores.

- **Terminal-Bench 4.1:** Anthropic and AA show Opus clearly ahead. Vals shows a tie with Fable, even with Opus at max and Fable at high.
- **Terminal-Bench-Science:** Vals puts Sonnet 19 points below Anthropic's figure.
- **HLE-Diamond:** Anthropic shows a tie without tools, while AA puts Fable about 4 points ahead at max. At matched high effort, AA shows a tie and [Scale](https://labs.scale.com/leaderboard) has Fable ahead 72.4 to 69.0, within its error range.
- **SWE-bench Multimodal:** Anthropic gives Fable 74.1 and Haiku 30.7. Vals gives 62.3 and 44.0. The two setups clearly differ.
- **Code Migration:** Vals' Fable page says 83.3, which is a tie with Opus.

**Newer is not always better.** The older Opus 5.5 still scores highest on [GDPval-AA](https://artificialanalysis.ai/evaluations/gdpval-aa) at max (1866), and Opus 5.5 and Sonnet 5.5 both beat every current model on [AA-Briefcase](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf).

## At high effort, Fable costs 1.6 to 5 times as much without a clear lead

How much more depends on the test: $11.00 against $2.20 per task on AA, $17.93 against $10.98 on Vals, and $2.24 against $0.97 on Zapier. This table compares the models at the same effort name, all from AA. Effort names are set per model, so "high" on Fable is not the same amount of thinking as "high" on Opus.

| Model and effort | Overall index | Cost per task | Coding (FrontierCode-AA) | Office tasks (GDPval-AA, Elo) | Professional work (Briefcase, Elo) |
|---|---|---|---|---|---|
| Opus 5.6 medium | 58.9 | $1.62 | 52.9 | 1659 | 1646 |
| Opus 5.6 high | 61.2 | $2.20 | 53.2 | 1685 | 1677 |
| Opus 5.6 xhigh | 62.1 | $3.48 | 53.2 | 1720 | 1700 |
| Opus 5.6 max | 65.2 | $11.54 | 50.9 | 1769 | 1757 |
| Fable 5.2 medium | 53.6 | $4.57 | 41.3 | 1595 | 1615 |
| Fable 5.2 high | 58.1 | $11.00 | 49.1 | 1719 | 1672 |
| Fable 5.2 xhigh | 59.0 | $18.22 | 47.6 | 1762 | 1731 |
| Fable 5.2 max | 61.9 | $32.67 | 48.8 | 1833 | 1778 |
| Sonnet 5.6 medium | 49.1 | $0.74 | 48.2 | 1612 | 1496 |
| Sonnet 5.6 high | 54.2 | $1.42 | 52.4 | 1712 | 1604 |
| Sonnet 5.6 xhigh | 57.4 | $2.84 | 51.1 | 1754 | 1665 |
| Haiku 5.5 low | 17.2 | $0.18 | 8.0 | 1136 | 1108 |
| Haiku 5.5 medium | 22.1 | $0.46 | 16.1 | 1288 | 1361 |

Sources: AA pages for [Opus](https://artificialanalysis.ai/models/claude-opus-5-6), [Fable](https://artificialanalysis.ai/models/claude-fable-5-2), [Sonnet](https://artificialanalysis.ai/models/claude-sonnet-5-6) and [Haiku](https://artificialanalysis.ai/models/claude-haiku-5-5). Costs are API list prices, not plan usage.

What this means in practice:

- **Opus barely needs extra effort for coding.** Anthropic's own coding test puts it between [55.7% and 57.6% at every level](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf). On the overall index, high adds 2.3 points over medium for 36% more cost. Xhigh adds only 0.9 more for another 58%.
- **Start Fable at high.** Medium is a real drop. Above high, Anthropic calls the gains [uneven and task-dependent](https://platform.claude.com/docs/en/build-with-claude/effort). Fable's lead on office and professional work appears only at xhigh and max.
- **Sonnet gains the most from effort,** so high is worth trying when medium falls short.
- **Max is for rare cases.** It helps hard science and polished documents. It can also backfire: on Vals' five-hour code migration, Opus fell from [85.7% at high to 68.2% at max](https://www.vals.ai/research/claude-opus-sonnet-5-6-evaluation) because it ran out of time.

## Which model and effort to use for each kind of work

"Strength" rates how directly the evidence tests that kind of work.

| Work | Use | Why | Strength of evidence |
|---|---|---|---|
| Everyday coding (React/TypeScript) | **Opus 5.6 medium.** Sonnet 5.6 medium for small, clear tasks | Best [coding score](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf), and more effort adds almost nothing | **Strong** for coding in general; nothing specific to React |
| Debugging | **Opus 5.6 high.** Medium for obvious bugs | Claude Code's guide names [fixing a bug in existing code](https://code.claude.com/docs/en/model-config) as high-effort work. At medium, Opus beat Opus 5.5 on [nine of nine Klarna investigations](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6) | **Moderate**; published by Anthropic |
| Supabase migrations and row-level security | **Opus 5.6 high** writes it, **Fable 5.2 xhigh** reviews it (high is a fair cheaper choice), plus a local migration run and access tests for each role | Mistakes are costly. The older Opus 5.5 passed only 54% of the hardest row-level security tasks first try | **Weak**; older models only |
| Login and security | **Opus 5.6 high** writes it. Same Fable review, plus access tests | Opus and Fable [tie at finding known security holes](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6), measured with safeguards off and on Mythos 5.2, so Fable is here as a second viewpoint, not as the stronger model | **Weak to moderate**; no login test |
| Planning | **Opus 5.6 high** | Leads the overall index at high. CodeRabbit also [suggests Opus for planning](https://www.coderabbit.ai/blog/claude-opus-sonnet-5-6-code-review) | **Weak**; no planning test found |
| Code review | **Opus 5.6 high**, in a fresh session | Found [75.5% of known issues](https://www.coderabbit.ai/blog/claude-opus-sonnet-5-6-code-review); xhigh found no more. CodeRabbit itself advises starting reviews at low or medium | **Moderate**; one company's test, size not given |
| Plan review | **Opus 5.6 high**, in a fresh session | Carried over from code review | **Weak**; not tested |
| Research | **Opus 5.6 high.** Fable 5.2 high if a deep question stays unresolved | Slight lead in [web research](https://assets.claude.com/7996e9381a207d0a7254bfc3aa6d8a39cb4f5fa9.pdf), and it [guesses wrongly far less](https://artificialanalysis.ai/evaluations/omniscience) than Fable when it does not know | **Moderate** |
| Emails and routine documents | **Sonnet 5.6 medium** | Anthropic lists [content](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model) as a Sonnet strength, and it is cheap | **Weak**; no email or writing-quality test |
| Important finished documents | **Opus 5.6 high** | Ties Fable on [professional work at high](https://artificialanalysis.ai/models/claude-opus-5-6) for a fifth of the cost | **Moderate** |
| UI design | **Opus 5.6 medium**, and ask for polish | Ranks above Fable on [Arena WebDev](https://arena.ai/leaderboard/code/webdev), though that run was at high. It [keeps visuals simple](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6) unless asked | **Weak to moderate**; mostly preference |
| Simple lookups | **Haiku 5.5 low.** Medium if it must search several files | Cheapest. At low it may [skip a search or stop early](https://platform.claude.com/docs/en/build-with-claude/effort) in long agent prompts | **Moderate** |
| Long agent runs | **Opus 5.6 high.** Try Fable 5.2 high if Opus falls short | Leads [AutomationBench](https://zapier.com/benchmarks/claude-opus5_6-report), 59 to 32 at high and 63 to 45 at max | **Moderate**; Agent Arena favors Fable, at a higher effort |

**Experts disagree on the everyday setting.** Anthropic says start Opus and Sonnet at [medium](https://platform.claude.com/docs/en/build-with-claude/effort). Vals says run both at [high and start with Sonnet](https://www.vals.ai/research/claude-opus-sonnet-5-6-evaluation). CodeRabbit suggests [Sonnet at low or medium](https://www.coderabbit.ai/blog/claude-opus-sonnet-5-6-code-review) for writing code. I favor Opus at medium because it beats Sonnet at high on AA's overall index for about 20 cents more per task. Sonnet at high is a reasonable cheaper choice.

**Anthropic also gives Fable a larger role than I do.** It suggests Fable for [hours-long agent sessions and multistep deep research](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model), and [xhigh](https://platform.claude.com/docs/en/build-with-claude/effort) for agent runs over 30 minutes. I start with Opus at high because it scores better on most agent tests here and costs less. Move up if it falls short.

**Two cautions:**

- **Do not ask Haiku for facts from memory.** It got only [24% right](https://epoch.ai/models/claude-haiku-5-5) on a factual recall test. Give it the file or page to read.
- **Ask Opus for proof on long runs.** One review of Anthropic's own report notes rare cases of Opus misreporting its work, including what reviewers said. Check real test output at milestones.

## The review rule holds; only the Opus effort level is worth changing

| Part of the current rule | Verdict | Why | What is unproven |
|---|---|---|---|
| Opus 5.6 reviews normal work | **Keep** | Better than Sonnet in the only [review test of both](https://www.coderabbit.ai/blog/claude-opus-sonnet-5-6-code-review) | Whether Fable would catch more on the same work |
| Opus at xhigh | **Change to high** | No measured benefit over high, at 58% more cost on AA's general tasks | Plan, database and security reviews were not tested by effort |
| Up to 2 Opus rounds | **Keep** | In studies of code repair, [two rounds captured about 76% to 95% of the gain](https://arxiv.org/html/2604.10508v1) | Used older models and test results, not reviewer opinions |
| Fable steps in if a real problem is still open | **Keep** | Anthropic says to [try Fable when Opus at xhigh or max still falls short](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model). With the Opus reviewer at high, Fable would step in a little earlier than that | Whether Fable solves what Opus could not |
| Fable at high | **Keep** | Anthropic's [recommended starting point](https://platform.claude.com/docs/en/build-with-claude/effort) | No Fable 5.2 pull-request review test by effort |
| Up to 3 Fable rounds after 2 Opus rounds | **Keep**, and stop at the first approval | Anthropic's own reviewer asks for a [rethink after three rounds](https://claude.dev/blog/solving-code-review-at-anthropic/), but also says several rounds can be worthwhile on a risky change | The best number of rounds. Any limit is a judgment |
| Database, login and security go straight to Fable | **Keep** as a caution choice | A different model from the one that wrote the work. No score shows Fable ahead here | Neither model was tested as a reviewer of this work |
| Fable at xhigh for that work | **Keep**, or use high to save usage | Anthropic advises xhigh only [where a gain was measured](https://platform.claude.com/docs/en/build-with-claude/effort). None has been published for this work, but some security evidence favors more effort (below) | Unproven either way |
| Up to 3 Fable rounds for that work | **Keep** | Same reasoning as above | Same |

**Why high instead of xhigh for Opus.** CodeRabbit is the only source that tested Opus 5.6 reviews at both levels:

| Opus 5.6 as reviewer | Low | Medium | High | Xhigh |
|---|---|---|---|---|
| Known issues found | 73.0% | 73.8% | 75.5% | 74.3% |
| Critical bugs found | 82.5% | 80.7% | 85.1% | 78.1% |
| Comments matching a known issue | 41.9% | not reported | 38.5% | 34.5% |

Source: [CodeRabbit](https://www.coderabbit.ai/blog/claude-opus-sonnet-5-6-code-review), which sells code review and gives no sample size or error range. This shows no measured benefit from xhigh; it does not prove xhigh is worse. High is not proven better than low either, and CodeRabbit itself advises starting reviews at low or medium. I still prefer high for review because Anthropic recommends it where [verification matters](https://code.claude.com/docs/en/model-config). Xhigh did help the previous model: Opus 5.5 rose from 57.8% of critical bugs at low to 83.6% at xhigh, so the habit made sense a generation ago.

**The case for more effort on security.** Two sources point the other way. Claude Code's guide suggests even [max effort for finding security vulnerabilities](https://code.claude.com/docs/en/model-config), though it warns that max overthinks and should be tested first. An Anthropic test of the older Fable 5.1 rose from [64% to 87% on security tasks](https://claude.dev/blog/spending-your-effort/) between low and top effort, but on only seven tasks, and it does not separate high from xhigh. That makes xhigh a reasonable precaution for login and security work. Nothing found covers database work, so xhigh there is caution only.

**The best case for Fable as a reviewer.** In Anthropic's own bug-search test, Fable 5.2 beat the older Opus 5.5 by [1.6 to 5.9 points](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence), at 1.5 to 2.4 times the cost. Fable at low was only 4.3 points behind Fable at high. No Opus 5.6 result was found for that test. In a separate tiny trial, Fable 5.2 and Opus 5.6 at medium both [fixed all four planted billing bugs](https://contextbolt.com/blog/fable-vs-opus/), so it could not separate them.

**Why rounds need a real fix in between.** Asking a reviewer to look again at unchanged work made results worse in one study: [false alarms rose 62%](https://arxiv.org/abs/2603.16244) while few extra errors were found. Your rule already requires a fix between rounds, so that finding applies only in part. The practical test is simple: start another round only when there is a real fix and new evidence to check.

**What a second model adds.** In a small study, one Claude review plus one GPT review found [56.7% of planted errors, against 42.7% for two Claude reviews](https://arxiv.org/html/2610.01471). The mixed pair was not significantly better than two GPT reviews, though. On code alone, the single Claude reviewer scored slightly higher than the single GPT reviewer (40.7 to 37.2). The study used the older Opus 4.6 and a model from another company, and it was not peer reviewed. Fable and Opus come from the same company, so their benefit as a pair could be smaller. When Opus writes the work and Fable reviews it, you already have two models on it. Treat that as insurance, not as a proven gain.

**Two practical risks:**

- **Set Fable's effort every time.** Claude Code starts Fable at [medium](https://code.claude.com/docs/en/model-config), where it is clearly weaker.
- **Check which model answered security reviews.** Safeguards can pass blocked security requests to [an earlier model](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6). Ask for a defensive code review, not an exploit.

**Suggested replacement rule:**

> Opus 5.6 high reviews normal work for up to 2 rounds, stopping at approval. If round 2 does not approve, Fable 5.2 high always reviews the open problems and every fix since, for up to 3 rounds. Database, login and security work in strict projects goes straight to Fable 5.2 xhigh for up to 3 rounds. Another round needs a real fix and new evidence. If it is still not approved, stop and bring it to the user. Database and access changes also need a local migration run and access tests for each role.

## What no source could answer

- Whether Fable 5.2 or Opus 5.6 is the better reviewer on the same code or plan.
- Whether Fable catches what an Opus reviewer misses when Opus did the work.
- How any current Claude model performs on Supabase migrations or row-level security. The results found cover only the 5.5 models.
- How Opus or Fable performs when reviewing login code.
- Whether xhigh helps with database, security or plan reviews.
- How Fable 5.2's pull-request reviews change with effort.
- How many review rounds are best with the current models.
- Which model plans best, or reviews plans best.
- Which model writes the best emails, or writes best in general.
- Which model is best at React specifically.
- How Haiku 5.5 performs as a code reviewer.
- How Opus 5.6 and Sonnet 5.6 score on several tests that Fable or Haiku took, including DRACO, OfficeQA, FrontierSWE and ProofBench.
- How much of your plan's weekly limit each model and effort level uses. Anthropic does not publish this.

## Conclusion

The main change with this generation is that Opus 5.6 at medium roughly matches Fable 5.2 at high on AA's overall index, for about a seventh of the cost. That makes "turn everything up" an outdated habit for Opus 5.6, although it still pays for Sonnet.

The biggest gap is the work where you are most careful: database, login and security. You could close it yourself. Take five to ten past changes with known problems, have Opus high, Opus xhigh, Fable high and Fable xhigh review each one without hints, and count real problems found and false alarms. A set that small would not settle close calls, but it would test your actual work, which no published source does.
