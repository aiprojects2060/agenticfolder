<div align="center">

# agenticfolder

**A ready, empty knowledge base folder that turns any AI into an agent for one subject.**

[![Release](https://img.shields.io/github/v/release/aiprojects2060/agenticfolder?label=release)](https://github.com/aiprojects2060/agenticfolder/releases/latest)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Windows 10 and 11](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D4)
![Template 1.3.3](https://img.shields.io/badge/template-1.3.3-2f4b7c)

<img src="docs/window-ready.png" alt="The agenticfolder window after it made a folder named Chess Club" width="760">

</div>

## What it is

agenticfolder is two things:

1. **The template.** A folder of plain Markdown files with pre-set instructions, a map of every file, recipes and a check. Open the folder with any AI, and the AI works only from the files in it. The AI looks in the folder first, names the note for each fact, and tells you what the folder does not know.
2. **The program.** One small Windows program. You write a name, choose a place, and it makes a ready, empty copy of the template there.

The folder does not need the program. It is plain folders and text files. No software owns it. You can move it, rename it, zip it, or put it in git.

## Download

Get the latest version from the [Releases page](https://github.com/aiprojects2060/agenticfolder/releases/latest).

| File | For |
|---|---|
| `agenticfolder.exe` | Windows 10 or 11, 64-bit. One file. No installation, no internet. |
| `agenticfolder-template-<version>.zip` | Any system. The empty template without the program. |
| `SHA256SUMS.txt` | The SHA-256 of each file, to check your download. |

The exe has no code signature. When you open it the first time, Windows SmartScreen can show "Windows protected your PC". Click **More info**, then **Run anyway**. To check the file first, run this in PowerShell and compare the result with `SHA256SUMS.txt`:

```powershell
Get-FileHash .\agenticfolder.exe -Algorithm SHA256
```

## How to use it

1. Open `agenticfolder.exe`.
2. Write the name of your subject, for example a company, a project, a course or an event.
3. Keep the place (your Documents folder) or click **Choose** for a different place. Click **Create folder**.
4. Click **Open folder**. Open the folder with your AI and say:

   > Read AGENTS.md and start.

The AI asks for the name of the subject and what the folder is for. Then give it what you know: files, a website or answers, in any language. It saves each source, writes the facts, and shows you each fact to confirm.

<img src="docs/window-start.png" alt="The agenticfolder window when it opens" width="560">

### Which AI

| AI | How to open the folder |
|---|---|
| Claude Code | Start it in the folder. It reads `CLAUDE.md`, which points to `AGENTS.md`. |
| Codex, Cursor, GitHub Copilot and other agents that read `AGENTS.md` | Open the folder as the project. |
| Gemini CLI | Start it in the folder. It reads `GEMINI.md`, which points to `AGENTS.md`. |
| A chat app (Claude, ChatGPT, Gemini) | Attach the folder or its files. With no file access, paste `AGENTS.md`. The AI asks for each file it needs. |

## What is in a new folder

```text
My Subject/
├── START HERE.md        the steps for the person
├── AGENTS.md            the entry file for every AI
├── CLAUDE.md            points to AGENTS.md
├── GEMINI.md            points to AGENTS.md
├── MAP.md               every folder and kind of file that may exist
├── STATE.md             now, next, open questions, history
├── 1_sources/           raw material, as received, never edited
├── 2_knowledge/         facts and lists, one per line, each with its source
├── 3_standards/         how results must look and read, and own recipes
├── 4_work/              one folder per piece of work: brief, result, check
└── _system/             the pre-set part: recipes, templates, presets, the check
```

### How the AI works in the folder

- **The folder is the only source.** The AI states only facts that are in a note of the folder, and names the note. It never fills a gap from memory.
- **You confirm the facts.** A fact stays `unconfirmed` until you say yes. The AI tells you when two sources disagree.
- **Work goes by recipe.** Recipes cover intake of sources, one document, a set of documents and a message. For other work, the AI writes a new recipe with your yes.
- **The AI stops and asks.** At each stop in a recipe the AI waits for you. It releases nothing and sends nothing without your yes.
- **Any AI can continue.** Each session ends with an update of `STATE.md`. Another AI, or the same one next week, continues from the same place.
- **The folder checks itself.** `python _system/check.py` finds files that are not on the map, broken links, changed sources and edits to the pre-set part. `_system/check.md` gives the same check as a written list, for an AI with no shell.

Presets give the starter notes for seven kinds of subject: business, course, organization, policy, project, research and system.

## Privacy

The program does not connect to the internet and collects no data. It writes only the new folder. Microsoft Edge WebView2 keeps a small data folder for the window in `%LOCALAPPDATA%\agenticfolder.desktop`.

The program never writes over a folder or a file. If an error stops it in the middle, it deletes only what it made.

## Requirements

- Windows 10 or 11, 64-bit.
- Microsoft Edge WebView2 Runtime. Windows 11 has it. If it is missing, the program tells you. Get it from [Microsoft](https://developer.microsoft.com/microsoft-edge/webview2/).

Version 1.0.0 was tested on Windows 11.

## Build from source

You need:

- [Rust](https://rustup.rs). `rust-toolchain.toml` selects version 1.100.1, and rustup installs it.
- Python 3, for the check of the template.
- The Microsoft C++ Build Tools (the "Desktop development with C++" workload).

Then run, from the repo folder:

```powershell
.\agenticfolder\build.ps1 -Test
```

The script checks the template, runs the tests, builds the program and puts `agenticfolder.exe` in `agenticfolder/`. The template is inside the exe, so run the script again after each change to `workspace-template/`. Put settings for your own computer, for example `CARGO_TARGET_DIR`, in `agenticfolder/build.local.ps1`. Git ignores that file.

## Repository layout

| Path | What it holds |
|---|---|
| [`workspace-template/`](workspace-template) | the empty template, version 1.3.3, sealed |
| [`agenticfolder/src/`](agenticfolder/src) | the Rust side: the checks of the name and the place, and the work on the files |
| [`agenticfolder/ui/`](agenticfolder/ui) | the window: HTML, CSS, JavaScript, the 3D agent and three.js 0.187.0 |
| [`agenticfolder/build.ps1`](agenticfolder/build.ps1) | the check of the template, the tests and the build |
| [`agenticfolder/screens/`](agenticfolder/screens) | the approved screens of version 1.0.0 |
| [`docs/`](docs) | the pictures of this page |

Built with [Tauri](https://tauri.app) 2.13 and [three.js](https://threejs.org) 0.187.

## Change the template

1. Edit the files in `workspace-template/`.
2. Raise the number in `workspace-template/_system/VERSION`.
3. Seal it: in `workspace-template/`, run `python _system/check.py --seal`.
4. Run `.\agenticfolder\build.ps1 -Test`.

A folder that the program made earlier keeps its old version. To update it, replace its whole `_system/` folder with the new one.

## Credits

The folder method follows the idea of folder structure as agent structure, from the Interpretable Context Methodology by Van Clief and McDermott.

## License

[MIT](LICENSE). three.js is MIT licensed, see [`agenticfolder/ui/vendor/three-LICENSE.txt`](agenticfolder/ui/vendor/three-LICENSE.txt).
