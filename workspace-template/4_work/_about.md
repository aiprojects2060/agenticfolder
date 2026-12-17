# Work - one folder per piece of work

Each request becomes one folder, named `YYYY-MM-DD_short-name`. The names inside it show the order of the work:

| Name | Holds | Made at |
|---|---|---|
| `1_brief.md` | the request word for word, the plan, and the status | the start |
| `2_result/` | the result and nothing else: plain files the person can open, edit and hand over | the build |
| `3_check.md` | the check report, the release line, and the fingerprint of each result file | the check |
| `4_sent.md` | when and how the result was sent | the sending, in `_system/recipes/message.md` |

- The status line in `1_brief.md` is one of: `planned`, `built`, `checked`, `released`, `sent`, `stopped`.
- The status must agree with what exists. `built` needs a file in `2_result/`. `checked` needs `3_check.md`. `released` needs `3_check.md` with `Result: pass` and with a `Released:` line that has the date and the name of the person. `sent` needs that and `4_sent.md`. So the folder itself shows the status, and the check reports a status line that says more than the files do.
- Only a person releases. An AI never writes a date and a name on the `Released:` line that no person gave.
- `2_result/` holds only the files that `1_brief.md` names: each file under Parts and each copy under Copies. The check reports a part that is missing and a file that the brief does not name.
- A result works outside this workspace. No link in it leaves `2_result/`, and it names no path of this workspace. It holds its own copy of each file it shows, in `2_result/files/`. `1_brief.md` lists each copy with its home, and the check compares the two.
- A result stays as it was checked. `python _system/check.py --fix` writes the fingerprint of each result file at the end of `3_check.md`. From then on the check reports a result file that changed. To change a result, do the check step of its recipe again and write `3_check.md` anew.
- Work reads facts from `2_knowledge/` and rules from `3_standards/`, and never from `1_sources/`. The brief points to the notes by path.
- A long project is also one folder here. It stays open until its status is `released` or `stopped`.
- `_index.md` has one line per folder, with its status.
