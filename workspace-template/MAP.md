# Map - every folder and kind of file that may exist

A file that matches no row here is an error. To add a new kind of file, add its row to "Grows" first, with the owner's yes, then create the file.

In a path, `*` stands for one name and `**` for everything below.

## Pre-set: the same in every workspace

| Path | Holds |
|---|---|
| `START HERE.md` | the steps for the person |
| `AGENTS.md` | the entry file for every AI. Its last part, below the marked line, belongs to this workspace. |
| `CLAUDE.md` | pointer to the entry file, for Claude Code |
| `GEMINI.md` | pointer to the entry file, for Gemini CLI |
| `1_sources/_about.md` | the rules of that folder |
| `2_knowledge/_about.md` | the rules of that folder |
| `3_standards/_about.md` | the rules of that folder |
| `4_work/_about.md` | the rules of that folder |
| `_system/**` | recipes, templates, presets, the check, the version |

## Kept current

| Path | Holds | Changed |
|---|---|---|
| `MAP.md` | this file | only by a new row under "Grows" |
| `STATE.md` | now, next, open questions, history | at the end of every session |
| `1_sources/_seal.txt` | the fingerprint of each source file | by `python _system/check.py --fix`, when a source is saved |
| `2_knowledge/_index.md` | one line per note | when a note is added or its `about:` line changes |
| `3_standards/_index.md` | one line per standard | the same |
| `4_work/_index.md` | one line per piece of work, with its status | when work is added or its status changes |

## Grows

| Path | Holds | Made from |
|---|---|---|
| `1_sources/**` | raw material, one dated folder per delivery | saved as received, by `1_sources/_about.md` |
| `2_knowledge/open.md` | what is not known yet | exists from the start |
| `2_knowledge/*.md` | one note per topic: facts and lists | `_system/templates/note.md` |
| `3_standards/*.md` | one note per standard: voice, look, format, wording | `_system/templates/standard.md` |
| `3_standards/files/*/**` | logos, photos, graphics, layouts, one folder per kind | copied from `1_sources/` at the intake, named in lower case with hyphens |
| `3_standards/keep-out.txt` | words and names that no result may contain, one per line | written by hand |
| `3_standards/recipes/*.md` | the owner's own recipes | `_system/templates/recipe.md` |
| `4_work/*/1_brief.md` | the request, the plan and the status of one piece of work | `_system/templates/brief.md` |
| `4_work/*/2_result/**` | the result of that work, and nothing else | `1_brief.md` names each file, under Parts or under Copies |
| `4_work/*/3_check.md` | the check report of that work, with its release line and the fingerprint of the result | `_system/templates/check.md` |
| `4_work/*/4_sent.md` | when and how the result was sent | `_system/recipes/message.md` |
