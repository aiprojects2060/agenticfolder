# Knowledge - facts and lists, each with its source

One note per topic. One fact or list entry per line. Every answer and every piece of work takes its facts from here. A fact that is only in `1_sources/` is written here first.

The line format:

`- {the fact} | source: {path of a file in 1_sources/} | {confirmed or unconfirmed}`

- A note holds its title, its headings and lines in this format. It holds nothing else: no paragraph, no table, no line under another line. The check reports every other line.
- A fact taken from a website or a file starts as `unconfirmed`. Only the owner makes it `confirmed`. A fact the owner states is `confirmed`, and its source is the file in `1_sources/` that holds the owner's words.
- Words and values taken exactly from a source go in double quotes, unchanged: a sentence, a name, a number, a colour code. The check looks for each one in the source file. Text outside the quotes is your own wording.
- One home per fact. A changed fact replaces its old line. Never keep both. Two sources that disagree go to `open.md` until the owner decides.
- In a workspace of the kind `system`, the facts are about files outside this folder. There the source is the path and the line of the file that owns the fact, as the preset says.
- A list (students, clients, products) is a note with one line per entry, in the same format.
- A note or a heading exists only when it has a line to hold. What is looked for and not found goes to `open.md`, one line each: what is missing, which note it belongs in, who can answer.
- `_index.md` has one line per note. Find the right note there, then load only that note.

A note holds one topic. Split a note that grows past about 1,500 words, unless it is a list.

A new note is a copy of `_system/templates/note.md`, named in lower case with hyphens.
