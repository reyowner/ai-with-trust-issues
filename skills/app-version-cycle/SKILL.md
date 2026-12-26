---
name: app-version-cycle
description: Take a phone app or game from an idea or phone feedback to a tested version. Not for a one-line fix or a website change. Use when the user wants to add, change or fix something in an app they use ("I wanna add this to the app", "what I saw on my phone"), reports a phone check ("all good on my phone"), or asks for the next version, a mockup or a new APK. Mockup first, build after their yes, push only when they say so.
---

# App version cycle

The user decides what the app should be, on paper and on the real device. You do everything in between. The project's own instructions win over this skill.

## 1. Understand and split

- Take phone feedback item by item, in the user's words. Find the cause of each in the code or data before proposing a fix.
- Check whether the installed version already has it. Ask which version is on the device if you cannot tell.
- When one screen has a problem, look for the same problem on the others and for other phones, not only theirs.
- Split the work into small versions, most useful first. Give each a goal, and list what needs their decision: data changes, new packages, new permissions, native code.

## 2. Mockup, then their yes

- For anything they will see, show a mockup before building. If no direction is chosen yet, show a few rough, clearly different options with a recommendation. Keep the app's current style unless they ask for a change.
- Get the mockup reviewed first if your standing rules ask for it.
- Approval usually comes with numbered changes. Repeat them as a list, apply all of them, and change nothing else.
- No build before a clear yes.

## 3. Build and test

1. Raise the version number, then build only what was approved.
2. Run the project's checks and tests, with a new test for each bug.
3. Run the user's exact case on an emulator or test device, plus a new user, large text and a failed save.
4. Test the update over the version they have now, with existing data. Nothing may be lost or changed by itself.
5. Never put real personal data in the code, tests, mockups or messages.
6. Get the review your standing rules ask for. Rebuild after the last fix, so the file they get is the one that passed.

## 4. Hand it over

- Give one file to install and where it is. Say whether to install over the old version.
- Say what changed in plain words, and what you could not test.
- Add a short numbered phone checklist with only what needs the real device. Test everything else yourself.

## 5. After their phone check

- "All good": commit. Push or release only if they said so; "if all good, push" counts once you have shown it is good.
- Problems: they become the next small version. Go back to step 1.
- Not tested: keep it on the checklist and say so. Never report it as working.
