# Check - prove the workspace follows its rules

Use when: the person asks to check the folder, at the end of a first build, and before work is released.

## With a shell

Run `python _system/check.py`. It prints each problem and ends with the count. Run the scripts of `_system/`; do not read them. This file lists everything it checks.

Run `python _system/check.py --fix` to do the three things a script does better than a person: rewrite the three `_index.md` files, record the fingerprint of each new file in `1_sources/`, and write the fingerprint of each checked result at the end of its `3_check.md`. Correct every other problem by hand, by the rule it names.

Run `python _system/check.py --trace` in the check step of a piece of work. It lists each quoted text, number, color code and address of a built result that is in no note. A listed value is not always wrong: say in `3_check.md` why it is right, or correct it.

## With no shell

Do the same checks by hand, in this order. Report each as pass, or as the list of files that fail. You cannot make or compare a fingerprint, so say in your report that the sources and the checked results were not compared.

1. **Pre-set.** `CLAUDE.md`, `GEMINI.md`, `START HERE.md`, the four `_about.md` files and everything in `_system/` are present and as delivered. `AGENTS.md` is as delivered above its marked line. If you changed one of them in this session, say so.
2. **Map.** Every file in the folder matches a row of `MAP.md`.
3. **Links.** Every link and every path in backticks points at a file that exists.
4. **Sources.** No file in `1_sources/` changed or went missing after it was saved. The script compares each file with its line in `1_sources/_seal.txt`. By hand: say if you changed one in this session.
5. **Facts.** A note in `2_knowledge/` or `3_standards/` holds its title, headings and lines that start with `- `, and no other line. Each of those lines ends with a source and with `confirmed` or `unconfirmed`. The source is a file in `1_sources/` that exists. Only a workspace of the kind `system` names sources outside the folder.
6. **Quotes.** Everything in double quotes, on a line whose source is a text file in `1_sources/`, such as `prices.xlsx.txt`, is in that file as written: a sentence, a name, a number, a colour code.
7. **Indexes.** Each `_index.md` has exactly one line per note or per work folder, in this form: `- [title](file) - about`, and for work `- [title](folder/1_brief.md) - about (status)`.
8. **Work.** Every folder in `4_work/` has a `1_brief.md` with a title, an about line and one of the six status words. The status agrees with the files, by the rule in `4_work/_about.md`. A work with the status `released` or `sent` has the line `Released: YYYY-MM-DD by {name}` in its `3_check.md`. No file in `2_result/` changed after its check: the script compares each one with its line at the end of `3_check.md`. No link in a result leaves `2_result/`, and no result names a path of this workspace.
9. **Copies.** `2_result/` holds exactly the files that the brief names under Parts and under Copies: no part is missing and no other file is there. Each copy is the same as its home.
10. **State.** The last part of `AGENTS.md` has the Subject and Kind lines. `STATE.md` has the Updated line and its four headings, and its Now section matches what is on disk.
11. **Files.** Each file in `3_standards/files/` is inside a folder for its kind, two levels deep at most, with a name in lower case and no spaces.
12. **Keep-out.** No file in a `2_result/` folder contains a word or name listed in `3_standards/keep-out.txt`.

## What the check cannot see

- Whether a fact is true. It only sees that the fact has a source, and that quoted words and values are in it.
- Whether a rewording of a source is fair. Only what is in double quotes is compared.
- Whether a claim in a result is supported. That is the check step of each recipe, written in `3_check.md`. The script only sees that the result did not change afterwards.
- Whether a person gave a release or a confirmation. It only sees that a release names a date and a person.
- Whether a result reads well. That is the person's check in each recipe.

## Done when

All twelve checks pass, or the person has the list of what fails and why.
