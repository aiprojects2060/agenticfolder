# Standards - how results must look and read

Knowledge says what is true. Standards say how a result must be made.

- One note per standard, for example the voice, the look, the format of a document, the wording rules. A new one is a copy of `_system/templates/standard.md`.
- Each line is one rule, in the line format of `2_knowledge/_about.md`, and a note holds nothing else. A rule the owner states is `confirmed`. A line taken from a website or a file says what that source does. It is `unconfirmed`, and it becomes a rule when the owner confirms it.
- An example or a value from a source is in double quotes, as the source has it. The check looks for each one in the source file.
- `files/` holds the files that results use: logos, photos, graphics, layouts. One folder per kind, two levels at most, names in lower case with hyphens, subject first and variant last: `logo-dark.png`. Intake copies a file here from `1_sources/` under its new name, and the source stays as the record. One copy of each file here.
- `recipes/` holds the owner's own recipes. A recipe here with the same file name as one in `_system/recipes/` is used in its place.
- `keep-out.txt` lists, one per line, each word, name or phrase that no result in `4_work/` may contain. The check finds each hit.
- `_index.md` has one line per standard.
