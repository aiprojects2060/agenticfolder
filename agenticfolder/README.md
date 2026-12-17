# agenticfolder, the program

One small Windows window. A person writes a name and chooses a place, and the program makes a ready, empty copy of `../workspace-template` there. The folder does not need the program after that. The [main README](../README.md) describes the product.

- **Build it.** Run `build.ps1` (add `-Test` to run the tests first). It puts `agenticfolder.exe` in this folder.
- **Change the template.** Edit `../workspace-template`, raise `_system/VERSION`, seal it (`python _system/check.py --seal` in that folder), then run `build.ps1`. The template is inside the exe, so an old exe makes the old template.
- **Change the window.** Edit `ui/`, then run `build.ps1`.
- **Settings for one computer.** Put them in `build.local.ps1` (for example `$env:CARGO_TARGET_DIR = 'D:\build\agenticfolder'`). Git ignores it.

| Folder or file | What it holds |
|---|---|
| `ui/` | the window: page, style, behaviour, the 3D agent and three.js 0.187.0 |
| `src/maker.rs` | the checks of the name and the place, and the work on the files, with the unit tests |
| `src/main.rs` | the window, the folder dialog and "Open folder" |
| `build.rs` | puts the files of `../workspace-template` into the exe |
| `screens/` | the screens that the owner approved on 2026-12-16 |
| `build.ps1` | the check of the template, the tests (`-Test`) and the build |
