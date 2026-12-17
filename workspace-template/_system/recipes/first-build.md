# First build - turn the empty folder into a workspace for one subject

Use when: the last part of `AGENTS.md` says `Subject: not started`.
Reads: `MAP.md`
Do NOT load: any preset in step 1 or 2. The intake in step 4 reads one preset, of the kind you chose.
Writes: the last part of `AGENTS.md`, `STATE.md`, and what `_system/recipes/intake.md` writes

## Steps

1. Take from the request what it already says. Ask the person only for the rest, a few questions at a time. What is the subject's name? What is this folder for? If it must only hold knowledge and answer questions, ask no more. If work repeats: which work, what leaves at the end of it, and where do you stop and check? Default for a question with no answer: write it in `STATE.md`, and make no own recipe in step 5.
2. Pick the kind from the answers: `business` (a company or a brand), `organization` (how an organization works), `policy` (a set of policies or procedures), `project` (one project with a goal and an end), `research` (a question to answer from sources), `course` (a course or a training) or `system` (a body of files that people or AIs change). If two fit, take the one that fits best. If none fits, such as for an event, a product or a house, use no preset and write `Kind: none`.

**Stop.** The person confirms the name and the kind. Default: the name as the request gives it, and the kind that fits it best.

3. In the last part of `AGENTS.md`, write the `Subject:` line, the `Kind:` line and the one sentence of what the workspace is.
4. Ask for sources: a website, files, or time for questions. Then do `_system/recipes/intake.md` with them. The intake creates each note of the preset when its first fact arrives. With no source yet, create no note.
5. For each kind of repeated work from step 1 that no recipe in `_system/recipes/` serves, do `_system/recipes/new-recipe.md`.
6. Do the check in `_system/check.md`.
7. Update `STATE.md`.
8. If the request also asks for work, such as a document or a kit, follow the row for it in `AGENTS.md` now.

## Done when

The check passes, the last part of `AGENTS.md` names the subject and the kind, and `STATE.md` names the next step.
