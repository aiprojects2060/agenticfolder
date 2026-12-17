# Intake - turn sources into knowledge

Use when: the person gives a website, files, a list or answers, or corrects a fact.
Reads: `1_sources/_about.md`, `2_knowledge/_about.md`, `3_standards/_about.md`, the `_index.md` of those two folders, the new sources, the preset of this workspace's kind in `_system/presets/` (none for `Kind: none`), then only the notes that receive facts
Do NOT load: notes that receive no fact, the other presets, and anything in `4_work/`.
Writes: `1_sources/`, `2_knowledge/`, `3_standards/`

## Steps

1. Save the raw material first, by the rules in `1_sources/_about.md`. The person's own words are raw material too: save a request, an answer or a correction that a fact comes from. Never edit a saved file. With a shell, run `python _system/check.py --fix` now: it records the fingerprint of each new file.
2. Read all of it once before you write a note. For a captured website, read `home.txt` and `home-look.txt`, and the `.txt` file of each other page. They are the source to name in a line. Do not open the `.html` and the style files. If you miss one thing, search for that one thing. Open a picture only when a line needs what it shows.
3. Write each fact into the note that owns its topic, under the heading it fits, as one line in the format of `2_knowledge/_about.md`. A fact from a website or a file is `unconfirmed`. A fact the person states or corrects is `confirmed`, and its source is the file of their words. Words and values taken exactly from a source go in double quotes, unchanged.
4. A fact that has no note or no heading yet: create the note and the heading that the preset names for its topic, as a copy of the template the preset names. If there is no preset or it names none, create a new note from `_system/templates/note.md`. Create a note or a heading only when it has a line to hold. Give a topic its own note when its lines would make another note pass about 1,500 words.
5. A fact that replaces an older one: change the line in place and point it to the new source. Never keep both. A `confirmed` line changes only by the person's word. When a source disagrees with a line and you cannot tell which is right, do not choose: keep the line, write the disagreement with both sources in `2_knowledge/open.md`, and ask at the Stop.
6. What a source shows about how results look and read goes into the notes of `3_standards/`, in the same line format: wording examples, colors, fonts, format rules. Write one line for each thing a result can reuse, such as one color or one text style, with all its values on that line. Such a line says what the source does. It is `unconfirmed` until the owner makes it a rule. Copy each logo, photo, graphic and layout that a result can use from `1_sources/` into `3_standards/files/`, by the rules in `3_standards/_about.md`.
7. Write each thing you looked for and did not find in `2_knowledge/open.md`.
8. Give the person the list of new notes, and of new and changed lines.

**Stop.** The person confirms or corrects each line. Save their answer as a source, then set each line they confirm to `confirmed`. Default: each line stays `unconfirmed`.

9. Update the `_index.md` files, or run `python _system/check.py --fix`. Update `STATE.md`.

## Done when

Every new line has a source and a status. Nothing found in the sources is missing from both the notes and `2_knowledge/open.md`.
