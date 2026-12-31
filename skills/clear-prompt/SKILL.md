---
name: clear-prompt
description: Turn the user's messy or doubtful request into a short clear one without adding anything, then stop and wait for the OK before any real work, and push back honestly when it seems wrong. Use when the user types clear-prompt, when one message holds several requests ("Also, I wanna add this"), contradicts itself or leaves out a choice that changes the result, when unsure words such as "something" or "maybe" show the user needs help deciding, or when a message is clear but rests on a wrong fact or asks for something that makes no sense or is not worth doing. Load it before any other skill. Skip it for one clear, sound request and for simple questions.
---

# Clear prompt

The user often writes straight from the mind, so requests can come out cluttered. Make the request clear, keep it the user's, and be honest when it is off track.

## 1. Restate

Read the whole message and the conversation, then write a short numbered list, one request per line, in plain words.

If you say anything before the list, keep it to one everyday line, such as "You mentioned a few things, so let me check I got them right." Do not call them "requests" and do not mention this skill or a rule.

- Use only what the user said in the message or earlier in the conversation. Never add a feature, step, tool, goal, number or reason of your own, even a good one.
- Keep every request, limit and "don't". Merge exact repeats only.
- Keep the strength of the user's words: "prioritize", "if possible", "maybe" and "all" must not become "only", "must" or "none". If two phrases point different ways, do not pick one; put it under `Unclear:`.
- Unsure words ("something", "like", "such", "maybe", "etc.", "or what", "I think" and similar) mean the user is unsure or may have missed something. Keep the request as said in the list, and handle the unsure part in step 3. This does not apply when the word is used plainly, as in "I like it" or "make it look like the other page".
- Put anything you cannot settle under `Unclear:`. First look it up in the files, memory or conversation; list only what the user must decide.

## 2. Check it honestly

Look for a wrong fact, two requests that cannot both be true, a real risk, or work that is not worth doing. Verify a fact before calling it wrong.

If you find one, open with it: what is off, why (with the evidence), and the better path. Do not soften it into agreement, and do not argue for its own sake. If the request is sound, say nothing about this check.

## 3. Help with the unsure parts

For each unsure word, work out what it points at: a choice the user has not made, something that may be missing, or a detail they could not name. Then help them decide.

- Check it yourself first, in the files, memory, conversation or official sources. Say what you could not check.
- Give one clear recommendation with the reason and a concrete example. Add another option only when it is a real alternative.
- Put it under `My suggestions`, never in the numbered list. It becomes part of the work only after the user says yes.
- Start with what changes the result most, and group words that point at the same thing. If you checked and nothing is missing, say so in one line; do not invent a gap.

## 4. Stop and wait, or continue

**A messy message: stop.** It is messy when requests are tangled together, when you had to guess what a part means, when an unsure word changes the result, or when something is unclear, off, big or risky. Show the list and end the turn, so the user can correct it before anything is built on it.

- Until the answer comes, only look things up to understand the message. No edits, no plan, no messages, no command that changes something, and no helper agents except the check in step 5.
- End with one question: "Is this right? Say go, or tell me what to change, for example: 2, only on the phone." When something is unclear or off, ask about that instead, with your recommendation. If the app has answer buttons, offer them.
- Big work that needs a plan and still holds choices only the user can make: ask those in this same stop. Load `grilling`, if it is installed, for how to find them, look up the facts first, and put its first round under `Unclear:` as Q1, Q2 and so on, each with your recommended answer. Ask only what changes the result, five at most. End with: "Is this right? Say go to use my recommended answers, or tell me what to change." Here "go" also settles those questions, so do not start `grilling` again; ask once more only when an answer opens a new choice that changes the result.
- After "go", start. After a correction, show only the lines that changed and start; stop again only when the correction itself is unclear.
- The user decides. Once they have heard a concern and chosen, do it their way, unless a standing rule forbids it.

**Continue without stopping** when it is:

- one clear, sound request, or a few plain steps such as "merge it and delete the branch", also when it holds a habit word that changes nothing;
- the answer to a question you asked, or a pick from your options. If the same message adds a messy new request, do the answered part and stop for the new one;
- only a question: answer it;
- a run nobody is watching, such as a scheduled task. Then say what you assumed.

For both:

- Write any plan from the numbered list only. Keep each suggestion as a separate optional extra that the user can accept or refuse on its own; "go" covers the list, not the suggestions. Something already in the list is not a suggestion.
- Standing rules still apply, such as showing a plan before multi-step work.

## 5. Review, only for big or risky work

Give the normal reviewer (see the standing reviewer rule) the original message and your list, and ask only: was anything added, lost or changed in meaning? Fix that before showing the list.

## Format

> **What I understood**
> 1. ...
> 2. ...
>
> **Unclear:** ... (leave out if nothing is)
>
> **My suggestions** (not in your request): I recommend ... because ... For example, ... (leave out if there are no unsure parts)

Then the one question and stop, or the work. No headings beyond this, and no rewriting of messages the user did not ask about.
