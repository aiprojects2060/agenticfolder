# System - the pre-set part of every workspace

This folder is the same in every workspace. No AI and no person edits it inside a workspace. A newer version replaces the whole folder and touches nothing else.

- `recipes/`: how each kind of work is done, step by step.
- `templates/`: the blank form of every file an AI may create.
- `presets/`: the starter notes for each kind of subject.
- `check.py` and `check.md`: the check of the whole folder, as a script and as a written list.
- `capture.py`: saves pages of a website as a source and writes short text files to read in their place.
- `seal.txt`: the fingerprint of each pre-set file. The check uses it to find an edited or added file. The workspace keeps two more fingerprints of its own: of each source in `1_sources/_seal.txt`, and of each checked result at the end of its `3_check.md`.
- `VERSION`: the version of this pre-set part.

The method follows the idea of folder structure as agent structure (Interpretable Context Methodology, Van Clief and McDermott).
