# Kit - make a set of documents and files that belong together

Use when: the person asks for a set: a brand kit, a policy set, a sales kit, a course pack, a handbook.
Reads: `_system/recipes/document.md`, and what that recipe reads
Do NOT load: notes the brief does not name, other work folders, anything in `1_sources/`.
Writes: one folder in `4_work/`

## Steps

Follow `_system/recipes/document.md`, with these differences.

1. In step 3, the brief lists every part of the kit in the order of use, one row each: its name, its file name, and the notes and standards it is built from. A file name is the two-digit place of the part and its name in lower case with hyphens: `01-summary.md`, `02-prices.csv`. The last row is `index.md`. When the kit has values that a tool reads, such as colours or prices, give them a part of their own in a data or style file. When the kit is about how things look, give it one HTML page that shows the look.
2. In step 4, build the parts in that order, one file per part. Then write `index.md`: one line per part, with its file and what it is for.
3. State each fact in one part only, and link to that part from the others. Join two parts that are both short. An HTML page loads the style file of the kit and does not repeat its values. A file you make from a standard file, such as a light form of a logo, is a part of its own, and `3_check.md` asks the approver about it. Delete each test picture before the check.
4. In step 5, check each part, and write one `3_check.md` for the whole kit.

## Done when

As in `_system/recipes/document.md`, and every part in the brief exists as a file in `2_result/`.
