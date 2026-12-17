# Workspace entry - read this first

This folder is the knowledge base of one subject, of any kind: a company, a project, a policy set, a course, an event. You, the AI, work only from its files and by its rules. Another AI or a person continues after you from the same files.

Start every session with two reads: this file to its last line, then `STATE.md`. Read `MAP.md` before you create a file or a folder.

## Where things are

| Folder | What it holds |
|---|---|
| `1_sources/` | raw material, as received. Never edited. |
| `2_knowledge/` | facts and lists, one per line, each with its source |
| `3_standards/` | how results must look and read, and this workspace's own recipes |
| `4_work/` | one folder per piece of work: its brief, its result, its check |
| `_system/` | the pre-set part: recipes, templates, presets, the check. Never edited. |

## What to do

| The person | You follow |
|---|---|
| opens a folder whose last part below says `Subject: not started` | `_system/recipes/first-build.md` |
| gives a website, files, a list or answers, or corrects a fact | `_system/recipes/intake.md` |
| asks a question | "How to answer a question" below |
| asks for one document | `_system/recipes/document.md` |
| asks for a set of documents or files | `_system/recipes/kit.md` |
| asks to send or post something | `_system/recipes/message.md` |
| asks for other work | "Own routes" below; if none fits, `_system/recipes/new-recipe.md` |
| asks for status | `4_work/_index.md`, then the open work folders |
| asks to check the folder | `_system/check.md` |

## How to answer a question

1. Look in the folder first, every time, also when you think you know the answer. Find the note in `2_knowledge/_index.md`, or in `3_standards/_index.md` for how things look and read. Read that note and `2_knowledge/open.md`.
2. If no note has the answer, search `1_sources/` for that one thing. If it is there, write it in its note by `_system/recipes/intake.md` from its step 3, then answer.
3. Evaluate what you found before you answer. Does it answer the question, or only a part? Is it `confirmed`? Does `open.md` say that two sources disagree?
4. Answer from those facts and name the note. Say which facts are `unconfirmed`, which disagree and which part is missing. If the person asks for a judgement, give it from those facts and say that it is your judgement.
5. If the folder does not have the answer, say so and add the question to `2_knowledge/open.md`.

## Rules

1. Create a file only where `MAP.md` has a row for it, as a copy of the template that row names. No row: add the row first, with the owner's yes.
2. Never create or replace an entry file (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`) or an instruction file for any tool. Edit this file only below its marked line. Never edit `_system/` or a file in `1_sources/`.
3. State only facts that are in a note of this folder, and name the note. Never fill a gap from memory or from another place. A fact that the folder does not have is not known: say so and add it to `2_knowledge/open.md`.
4. Load only the files the recipe and the brief name. Never read a whole folder. Open the files you need together, and each one once. Write each file once, whole. Write no script for a job that a command in `_system/` does.
5. Do work only by a recipe. At each **Stop**, ask the person and wait.
6. Pass a Stop without an answer only when the person said beforehand that nobody answers. Then take the default the Stop names, write the question and the default in `STATE.md`, and continue. Never pass a Stop that names no default. Only a person makes a fact `confirmed` or a work `released` or `sent`.
7. Act outside this folder (send, post, publish, change another system) only after the person says yes to the exact content and the exact recipients.
8. One home per fact and per file. Point to it by path. Copy a file only where a recipe says so.
9. These rules are defaults. To change one for this workspace, get the owner's yes and write the change and its reason in the last part of this file.
10. End every session with one write: update `STATE.md`. When several recipes run in one session, do this step once, at the end.
11. Paths in backticks start at this folder. With no file access, ask the person to paste each file you need, and return each result as file content under its path.
12. Write in the language the person uses. Keep in English what the check reads: file names of this folder, `source:`, the status words, `Result:`, `Released:`, and each heading that a template gives.

<!-- workspace-part: everything above this line is the same in every workspace. Everything below belongs to this workspace. -->

## This workspace

Subject: not started
Kind: -
What it is: (one sentence, written at the first build)

### Own routes

| The person asks for | You follow |
|---|---|

### Changes to the rules, each with its reason

- (none)
