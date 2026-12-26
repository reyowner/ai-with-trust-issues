---
name: ticket-close-out
description: Find out if a ticket, task or pull request is really finished, and finish the small steps at the end. Use when the user asks "are we done here?", "are we good now?", "can we merge it?", "anything left?" or "do we need a comment?", and before you call a ticket done yourself. Compares the work with everything the ticket asked for, checks it live, and ends with done, or exactly what is left and who it waits on.
---

# Ticket close-out

Steps get missed at the end, when the work already feels finished. Go through all of them. The project's own rules on merging, notes and status win over this skill.

## 1. Compare with the request

Open the ticket again, with its comments, and any "done when" list. Mark each point: met with proof, not met, or changed by a later decision. Do not work from memory. Mention anything extra that was built.

## 2. Check the state of the work

- **Before a merge:** checks green on the latest commit, review done on that same commit, no conflicts, nothing uncommitted, comments answered, nobody else must approve first, and any database or setup step in the right order.
- **After a merge:** it is really deployed. Look at the live page, data or log, not only the code. Read only.
- **More than one part:** list every part with its state. One merged part does not finish the ticket, even if the tracker closed it by itself.

If the user asked to merge and everything above is good, do it as they said. If something is not, say what first.

## 3. The people part

- Does someone still need to review, decide or do something? Name what, and who.
- Is a comment or a done note really needed? If yes, draft it: why it was needed, what changed, how it was checked. If not, say no comment is needed.
- Post, send or change a status only with the user's yes, unless a standing rule already allows it.

## 4. Tidy up

Set the status and the chat title as the project's rules say. Note any follow-up that is real work, and drop ideas nobody asked for. Check that scheduled checks or background work for this ticket are finished or listed as open.

## 5. Answer

Answer the question they asked, first. "Can we merge it?" gets yes or no, with the reason. "Are we done?" gets **Done** or **Not yet**. Then a short table: what was asked, proof, state. For "Not yet", end with a numbered list of what is left and who each item waits on. A check that has not happened yet is "not yet", not "done".
