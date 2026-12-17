# Sources - raw material, as received

Everything the person gives is saved here first, before any fact is written anywhere.

- One folder per delivery, named `YYYY-MM-DD_what-it-is`, for example `2026-03-04_website` or `2026-03-04_owner`.
- A website, with a shell: run `python _system/capture.py ADDRESS --to 1_sources/YYYY-MM-DD_website`. It saves the page, its style files and its images as the server sent them, and writes two short text files: `home.txt` with the visible text and the links, and `home-look.txt` with the fonts, colours, and the form of text, buttons, boxes and images. It also names the other pages of the website. Capture those that the request needs, in one call.
- A website, with no shell: save one text file per page, with the page address on the first line and the visible text below it, as found.
- Files: as received, under their own names. For a file that is not plain text, such as Word, Excel, PDF, a picture or a recording, also save what it says in a text file beside it, as `prices.xlsx.txt`. A fact names that text file as its source.
- The person's own words, when a fact comes from them: a request, an answer, a correction. One text file with the words as given, the person's name if they gave it, and the date.
- Nothing here is edited or deleted afterwards. A newer version is a new delivery.
- `_seal.txt` holds the fingerprint of each file here. `python _system/check.py --fix` adds a line for each new file. From then on the check reports a file that changed or went missing.

Every line in `2_knowledge/` and in the notes of `3_standards/` points back to a file here. The recipe is `_system/recipes/intake.md`.
