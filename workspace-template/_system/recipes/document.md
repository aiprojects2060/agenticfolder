# Document - make one document from the knowledge

Use when: the person asks for one document: a proposal, a policy, a report, a post, a letter, a lesson.
Reads: `4_work/_about.md`, `_system/templates/brief.md`, `_system/templates/check.md`, `2_knowledge/_index.md`, `3_standards/_index.md`, then only the notes the brief names
Do NOT load: notes the brief does not name, other work folders, anything in `1_sources/`.
Writes: one folder in `4_work/`

## Steps

1. Create the work folder by the rules in `4_work/_about.md`. Create its `1_brief.md` from `_system/templates/brief.md`. Put the request in it word for word.
2. If the request does not say who the document is for, or what they do with it, ask. Default: a reader outside this workspace, who gets `2_result/` alone.
3. Fill the brief: the one part, its file name in lower case with hyphens, and the notes and standards it is built from. Under Blocked, list each fact the document needs that is in `2_knowledge/open.md` or in no note.

**Stop.** The person approves the brief. For each blocked item the person decides: supply the fact, which is a run of `_system/recipes/intake.md`, or leave it out. Default: the brief as written, with each blocked item left out of the document.

4. Write the document into `2_result/` in the work folder, from the named notes only and by the named standards. Use the format that its reader uses: Markdown for text to read, HTML that opens with no network for a page to look at, and a data or style file (`.csv`, `.json`, `.css`) for values that a tool reads. A format that the request or a standard names comes first. Copy each file the document shows from `3_standards/files/` into `2_result/files/`, and list each copy with its home under Copies in the brief. Put nothing in `2_result/` that the brief does not name. Set `status: built`.

A fact that is found missing during the build is never taken from `1_sources/` inside this work. Add it to Blocked. If a saved source holds it, do `_system/recipes/intake.md` from its step 3 for that fact, then continue here.

**Stop.** The person reads the document and may edit it in place. Default: no edit.

5. Check what is in `2_result/` now. With a shell, run `python _system/check.py --trace`. It compares each quoted text, number, color code and address of the result with the notes, lists those that no note has, and counts the unconfirmed lines. With no shell, compare them by reading. Then go through the result once yourself, and do not open again a file that you wrote in this session and nobody changed. Look for two things a script cannot see: a statement in your own words that no note supports, and a "never" or "always" rule that it breaks. Fix what fails. A fix that changes the meaning becomes a question. Write `3_check.md` from `_system/templates/check.md`, in fewer than 500 words: name what failed or needs a person, and do not list what passed line by line. Its `Result:` line is `pass` or `fail`. A fail stops the work here until the result is corrected. Under "Not confirmed", name each note with `unconfirmed` lines that the result uses. Leave `Released: no`. Set `status: checked`.
6. With a shell, run `python _system/check.py --fix`. It writes the fingerprint of each result file at the end of `3_check.md`. A result that changes after this point needs step 5 again, with `3_check.md` written anew.

**Stop.** The approver reads `3_check.md`, answers its questions and releases the document. Then write `Released: {the date} by {the approver's name}` in `3_check.md` and set `status: released`. No default: with no person, the work ends here with `status: checked`.

7. Update `4_work/_index.md` and `STATE.md`.

## Done when

The brief says `status: released` and `3_check.md` has no open question. With no person: the brief says `status: checked`, and `STATE.md` names `3_check.md` as waiting for the approver.
