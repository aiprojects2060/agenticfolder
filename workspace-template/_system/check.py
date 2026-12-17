#!/usr/bin/env python3
"""Check a workspace against its own rules. Standard library only, no network.

    python _system/check.py          check everything; exit 1 on any problem
    python _system/check.py --fix    also rewrite the three _index.md files, record the fingerprint
                                     of each new source file, and seal each result that was checked
    python _system/check.py --trace  compare each built result with the notes: list every quoted text,
                                     number, colour code and address of the result that is in no note
    python _system/check.py --seal   for the maker of a new version only: write seal.txt

Run it from anywhere. The workspace is the folder that holds _system/.

What it checks:
  1. preset   every pre-set file exists and is unchanged; nothing was added to _system/.
              AGENTS.md is compared only above its marked line; the part below belongs to the workspace.
  2. map      every file on disk matches a row of MAP.md
  3. links    every markdown link and every backticked workspace path points at a real file
  4. sources  no file in 1_sources/ changed or went missing after its fingerprint was recorded
  5. facts    a note in 2_knowledge/ or 3_standards/ holds headings and fact lines, and nothing else;
              every fact line has a status and a source that is a real file in 1_sources/
  6. quotes   words and values in double quotes, on a line whose source is a text file in 1_sources/,
              are in that file
  7. indexes  each _index.md lists exactly the notes or work folders that exist
  8. work     every work folder has a 1_brief.md; its status agrees with the files that exist;
              a released work names the date and the person; no result file changed after its check;
              no link in a result leaves 2_result/
  9. copies   2_result/ holds exactly the parts and the copies that the brief names;
              a copy is the same as its home
 10. state    the subject is named in AGENTS.md, and STATE.md has its line and headings
 11. files    names and depth in 3_standards/files/
 12. keep-out no result in 4_work/ contains a word or name listed in 3_standards/keep-out.txt
It also notes, without failing, a note that is long enough to split, a STATE.md or a history that is
long enough to cut, and a released result whose copy is older than its home.
"""
import hashlib
import html
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
SEAL = "_system/seal.txt"
SRC_SEAL = "1_sources/_seal.txt"
SRC_SEAL_HEAD = ("# The fingerprint of each file in 1_sources/, taken when the file was first recorded.\n"
                 "# Written by: python _system/check.py --fix. Do not edit by hand.\n")
MARKER = "<!-- workspace-part"
SKIP_DIRS = {".git", "__pycache__"}
JUNK = {".DS_Store", "Thumbs.db", "desktop.ini"}
PRESET = [
    "START HERE.md", "AGENTS.md", "CLAUDE.md", "GEMINI.md",
    "1_sources/_about.md", "2_knowledge/_about.md", "3_standards/_about.md", "4_work/_about.md",
]
NOTE_FOLDERS = ["2_knowledge", "3_standards"]
NOT_NOTES = {"_about.md", "_index.md", "open.md"}
BRIEF, RESULT, REPORT, SENT = "1_brief.md", "2_result/", "3_check.md", "4_sent.md"
STATUSES = {"planned", "built", "checked", "released", "sent", "stopped"}
CLOSED = {"released", "sent", "stopped"}
HAS_RESULT = {"built", "checked", "released", "sent"}
TEXT = {".md", ".txt", ".csv", ".html", ".htm", ".json", ".css", ".xml", ".svg"}
SPLIT_AT = 1500
HISTORY_MAX = 10
STATE_MAX = 300
TOP = r"(?:1_sources|2_knowledge|3_standards|4_work|_system)"
WS_PATH = re.compile(rf"^{TOP}/[^\s{{}}*<>|]+\.[A-Za-z0-9]+$")
MD_LINK = re.compile(r"\[[^\]]*\]\((<[^>]+>|[^)\s]+)\)")
TICK = re.compile(r"`([^`]+)`")
MAP_ROW = re.compile(r"^\|\s*`([^`]+)`\s*\|")
FACT = re.compile(r"^- .+ \| source: (.+?) \| (confirmed|unconfirmed)$")
SOURCED = re.compile(r"\| source: (1_sources/[^|]+?)\s*(?:\|.*)?$")
QUOTED = re.compile(r'"(\S(?:[^"]*\S)?)"')
COPY = re.compile(r"^- `([^`]+)` is a copy of `([^`]+)`$")
HEADING = re.compile(r"^#{1,6} \S")
RELEASED = re.compile(r"^Released:\s*\d{4}-\d{2}-\d{2} by \S", re.M)
ATTR_LINK = re.compile(r"""(?:href|src)\s*=\s*["']([^"']+)["']""", re.I)
ADDRESS = re.compile(r"https?://[^\s<>\"'`)|]+|[\w.+-]+@[\w-]+\.[\w.-]*\w")
HEX = re.compile(r"#[0-9a-fA-F]{6}\b")
NUMBER = re.compile(r"(?<![\w.,#/-])[$€£]?\d[\d.,]*\d\s?%?(?![\w/]*[-/]\d)|(?<![\w.,#/-])(?:[$€£]\d|\d\s?%)")
URL_LIKE = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//|#)", re.I)
RESULT_SEAL_HEAD = "## Sealed result"
RESULT_SEAL_NOTE = ("Written by `python _system/check.py --fix`. A result file that changes after this point "
                    "needs a new check, with this report written anew.")
RESULT_SEAL_LINE = re.compile(r"^- (2_result/.+) \| sha256: ([0-9a-f]{64})$")
INDEX_HEAD = "<!-- one line per entry; rebuilt by: python _system/check.py --fix -->\n# Index of {}\n\n"


def all_files():
    out = []
    for p in ROOT.rglob("*"):
        rel = p.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in rel.parts) or p.name in JUNK or not p.is_file():
            continue
        out.append(rel.as_posix())
    return sorted(out)


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8-sig", errors="replace")


def write(rel, text):
    (ROOT / rel).write_text(text, encoding="utf-8", newline="\n")


def workspace_part(text):
    """The lines of AGENTS.md below the marked line."""
    at = text.find(MARKER)
    return text[at:] if at != -1 else ""


def digest(rel):
    """The fingerprint of a file. Line ends are made the same first, so a move between systems changes nothing."""
    data = (ROOT / rel).read_bytes().replace(b"\r\n", b"\n")
    if rel == "AGENTS.md":
        at = data.find(MARKER.encode())
        if at != -1:
            data = data[:at]
    return hashlib.sha256(data).hexdigest()


def preset_set(files):
    system = [f for f in files if f.startswith("_system/") and f != SEAL]
    return sorted(set(PRESET) | set(system))


def seal_lines(rel):
    """The `fingerprint  path` lines of a seal file, as {path: fingerprint}."""
    out = {}
    for line in read(rel).splitlines():
        if line.strip() and not line.startswith("#") and "  " in line:
            value, path = line.split("  ", 1)
            out[path.strip()] = value.strip()
    return out


def front(text):
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    out = {}
    for line in text[3:end].splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            out[key.strip()] = value.strip()
    return out


def body_lines(text):
    """Lines outside the frontmatter and outside fenced code blocks."""
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            text = text[end + 4:]
    fenced = False
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
            continue
        if not fenced:
            yield line


def note_lines(text):
    """Every line of a note below its frontmatter. A fence is a line like any other here."""
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            text = text[end + 4:]
    return text.splitlines()


def kind(files):
    """The Kind line of this workspace, from the last part of AGENTS.md."""
    part = workspace_part(read("AGENTS.md")) if "AGENTS.md" in files else ""
    m = re.search(r"^Kind:\s*(\S+)", part, re.M)
    return m.group(1) if m else ""


def brief_parts(text):
    """The file names in the Parts table of a brief, each as a path below 2_result/."""
    out, inside = [], False
    for line in body_lines(text):
        if line.startswith("## "):
            inside = line.strip() == "## Parts"
            continue
        if not inside or not line.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        name = cells[1].strip("`").strip()
        if not name or "{" in name or name.lower() == "file" or set(name) <= set("-: "):
            continue
        name = re.sub(r"^(?:4_work/[^/]+/)?2_result/", "", name)
        out.append(name)
    return out


def plain(text):
    """Lower case, straight quotes, single spaces, one form for each accent: the form in which a quote is compared."""
    text = re.sub("[‘’‚]", "'", re.sub("[“”„«»]", '"', unicodedata.normalize("NFC", text)))
    return re.sub(r"\s+", " ", text).strip().lower()


def glob_to_regex(pattern):
    out = ""
    i = 0
    while i < len(pattern):
        if pattern.startswith("**", i):
            out += ".*"
            i += 2
        elif pattern[i] == "*":
            out += "[^/]*"
            i += 1
        else:
            out += re.escape(pattern[i])
            i += 1
    return re.compile(out)


def is_note(rel, folder):
    path = Path(rel)
    return path.parent.as_posix() == folder and path.suffix == ".md" and path.name not in NOT_NOTES


def check_preset(files, problems):
    if SEAL not in files:
        problems.append(f"preset: {SEAL} is missing")
        return
    sealed = seal_lines(SEAL)
    for rel, value in sealed.items():
        if rel not in files:
            problems.append(f"preset: {rel} is missing")
        elif digest(rel) != value:
            where = " above its marked line" if rel == "AGENTS.md" else ""
            problems.append(f"preset: {rel} was edited{where}")
    for rel in preset_set(files):
        if rel not in sealed:
            problems.append(f"preset: {rel} was added and is not part of this version")
    if "AGENTS.md" in files and MARKER not in read("AGENTS.md"):
        problems.append("preset: AGENTS.md has lost its marked line")


def check_map(files, problems):
    if "MAP.md" not in files:
        problems.append("map: MAP.md is missing")
        return
    rows = [glob_to_regex(m.group(1)) for line in read("MAP.md").splitlines()
            for m in [MAP_ROW.match(line)] if m]
    for rel in files:
        if not any(r.fullmatch(rel) for r in rows):
            problems.append(f"map: {rel} matches no row of MAP.md")


def check_links(files, problems):
    for rel in files:
        if not rel.endswith(".md") or rel.startswith(("1_sources/", "_system/templates/")):
            continue
        folder = (ROOT / rel).parent
        for line in body_lines(read(rel)):
            for m in MD_LINK.finditer(re.sub(r"`[^`]*`", "", line)):  # a link inside backticks is an example
                target = m.group(1).strip("<>").split("#")[0]
                if not target or re.match(r"^[a-z]+:", target) or "{" in target:
                    continue
                if not (folder / target).exists():
                    problems.append(f"links: {rel} links to {target}, which does not exist")
            for m in TICK.finditer(line):
                target = m.group(1)
                if WS_PATH.match(target) and not (ROOT / target).exists():
                    problems.append(f"links: {rel} names `{target}`, which does not exist")


def check_sources(files, problems, fix):
    """A source is saved once and never edited: compare each file with the fingerprint recorded for it."""
    sealed = seal_lines(SRC_SEAL) if SRC_SEAL in files else {}
    have = [f for f in files if f.startswith("1_sources/") and f not in ("1_sources/_about.md", SRC_SEAL)]
    for rel in have:
        if rel in sealed and digest(rel) != sealed[rel]:
            problems.append(f"sources: {rel} was changed after it was saved")
    for rel in sealed:
        if rel not in files:
            problems.append(f"sources: {rel} was saved and is now missing")
    new = [f for f in have if f not in sealed]
    if not new and SRC_SEAL in files:
        return
    if fix:
        text = read(SRC_SEAL) if SRC_SEAL in files else SRC_SEAL_HEAD
        text = text.rstrip("\n") + "\n" + "".join(f"{digest(rel)}  {rel}\n" for rel in new)
        write(SRC_SEAL, text)
        print(f"recorded {len(new)} new files in {SRC_SEAL}")
    elif new:
        problems.append(f"sources: {len(new)} new file(s) with no fingerprint yet, the first is {new[0]}: "
                        "run check.py --fix")
    else:
        problems.append(f"sources: {SRC_SEAL} is missing: run check.py --fix")


def check_facts(files, problems):
    """A note is data: headings and fact lines. Each fact line has a status and a source that exists."""
    outside_sources = kind(files) == "system"  # that kind maps files outside the workspace
    for rel in files:
        if not (is_note(rel, "2_knowledge") or is_note(rel, "3_standards")):
            continue
        for line in note_lines(read(rel)):
            line = line.rstrip()
            if not line or HEADING.match(line):
                continue
            if not line.startswith("- "):
                problems.append(f"facts: {rel}: a line is not a heading and not a fact line: {line[:70]}")
                continue
            m = FACT.match(line)
            if not m:
                problems.append(f"facts: {rel}: a line has no source or no status: {line[:70]}")
                continue
            source = re.sub(r"\s+\(.*\)$", "", m.group(1).strip())
            if source.startswith("1_sources/"):
                if source not in files:
                    problems.append(f"facts: {rel}: source {source} does not exist")
            elif not outside_sources:
                problems.append(f"facts: {rel}: the source of a line is not a file in 1_sources/: {line[:70]}")


def check_quotes(files, problems):
    """Everything in double quotes on a sourced line is in the source: a sentence, a name, a number, a code."""
    cache = {}
    for rel in files:
        if not (is_note(rel, "2_knowledge") or is_note(rel, "3_standards")):
            continue
        for line in body_lines(read(rel)):
            m = SOURCED.search(line.rstrip()) if line.startswith("- ") else None
            if not m:
                continue
            target = re.sub(r"\s+\(.*\)$", "", m.group(1).strip())
            if Path(target).suffix.lower() not in TEXT or target not in files:
                if target + ".txt" in files:
                    problems.append(f"quotes: {rel}: name {target}.txt as the source, not {target}")
                continue  # a missing source is reported by the facts check; a binary one cannot be read
            if target not in cache:
                text = read(target)
                cache[target] = (plain(text), plain(html.unescape(text)))
            for q in QUOTED.findall(re.sub("[“”„«»]", '"', line[:m.start()])):
                end = "" if re.search("[\u0e00-\u0e7f\u3040-\u30ff\u3400-\u9fff]", q) else r"\w"  # no spaces in these scripts
                whole = re.compile(rf"(?<!{end}){re.escape(plain(q))}(?!{end})" if end else re.escape(plain(q)))  # a whole value
                if not any(whole.search(form) for form in cache[target]):
                    problems.append(f"quotes: {rel}: this is not in {target}: \"{q[:60]}\"")


def index_lines(folder, files, problems, fix):
    lines = []
    if folder == "4_work":
        works = sorted({f.split("/")[1] for f in files if f.startswith("4_work/") and f.count("/") >= 2})
        for work in works:
            brief = f"4_work/{work}/{BRIEF}"
            if brief not in files:
                problems.append(f"work: 4_work/{work}/ has no {BRIEF}")
                continue
            fm = front(read(brief))
            if not fm.get("title") or not fm.get("about"):
                problems.append(f"work: {brief} has no title or no about line")
                continue
            status = fm.get("status", "")
            if status not in STATUSES:
                problems.append(f"work: {brief} has status '{status}', which is not one of {sorted(STATUSES)}")
                continue
            check_status(work, status, files, problems, fix)
            lines.append(f"- [{fm['title']}]({work}/{BRIEF}) - {fm['about']} ({status})")
    else:
        for rel in files:
            if not is_note(rel, folder):
                continue
            fm = front(read(rel))
            if not fm.get("title") or not fm.get("about"):
                problems.append(f"indexes: {rel} has no title or no about line")
                continue
            lines.append(f"- [{fm['title']}]({Path(rel).name}) - {fm['about']}")
    return sorted(lines)


def check_status(work, status, files, problems, fix):
    """The status line must not say more than the files in the work folder show."""
    base = f"4_work/{work}/"
    results = [f for f in files if f.startswith(base + RESULT)]
    report = read(base + REPORT) if base + REPORT in files else None
    passed = bool(report and re.search(r"^Result:\s*pass\b", report, re.M))
    if status in ("built", "checked", "released", "sent") and not results:
        problems.append(f"work: {base} has status '{status}' and no file in {RESULT}")
    if status in ("checked", "released", "sent"):
        if report is None:
            problems.append(f"work: {base} has status '{status}' and no {REPORT}")
        elif not re.search(r"^Result:\s*(pass|fail)\b", report, re.M):
            problems.append(f"work: {base}{REPORT} has no 'Result: pass' or 'Result: fail' line")
        else:
            check_result_seal(base, results, report, problems, fix)
    if status in ("released", "sent") and report is not None and not passed:
        problems.append(f"work: {base} has status '{status}', and its {REPORT} does not say 'Result: pass'")
    if status in ("released", "sent") and report is not None and not RELEASED.search(report):
        problems.append(f"work: {base} has status '{status}', and its {REPORT} has no line "
                        "'Released: YYYY-MM-DD by {name of the person}'")
    check_result_links(base, results, problems)
    if status == "sent" and base + SENT not in files:
        problems.append(f"work: {base} has status 'sent' and no {SENT}")


def check_result_seal(base, results, report, problems, fix):
    """A checked result stays as it was checked: compare each file with the fingerprint in the report."""
    now = {f[len(base):]: digest(f) for f in results}
    head = re.search(rf"^{re.escape(RESULT_SEAL_HEAD)}\s*$", report, re.M)
    if not head:
        if fix:
            lines = [RESULT_SEAL_HEAD, "", RESULT_SEAL_NOTE, ""]
            lines += [f"- {name} | sha256: {value}" for name, value in sorted(now.items())]
            write(base + REPORT, report.rstrip("\n") + "\n\n" + "\n".join(lines) + "\n")
            print(f"sealed {len(now)} result files in {base}{REPORT}")
        else:
            problems.append(f"work: {base}{REPORT} has no fingerprint of the result yet: run check.py --fix")
        return
    sealed = {}
    for line in report[head.end():].splitlines():
        m = RESULT_SEAL_LINE.match(line.strip())
        if m:
            sealed[m.group(1)] = m.group(2)
    for name, value in sorted(now.items()):
        if name not in sealed:
            problems.append(f"work: {base}{name} was added after the check in {REPORT}")
        elif sealed[name] != value:
            problems.append(f"work: {base}{name} was changed after the check in {REPORT}")
    for name in sorted(sealed):
        if name not in now:
            problems.append(f"work: {base}{name} was removed after the check in {REPORT}")


def check_result_links(base, results, problems):
    """A result works outside the workspace: no link leaves 2_result/, and no workspace path is named."""
    root = (ROOT / base / RESULT).resolve()
    for rel in results:
        suffix = Path(rel).suffix.lower()
        if suffix not in (".md", ".html", ".htm"):
            continue
        folder = (ROOT / rel).parent
        targets = []
        for line in body_lines(read(rel)):
            if suffix == ".md":
                targets += [m.group(1).strip("<>") for m in MD_LINK.finditer(re.sub(r"`[^`]*`", "", line))]
                for m in TICK.finditer(line):
                    if WS_PATH.match(m.group(1)):
                        problems.append(f"work: {rel} names the workspace path `{m.group(1)}`. "
                                        "A result must work outside the workspace.")
            else:
                targets += ATTR_LINK.findall(line)
        for target in targets:
            target = unquote(target.split("#")[0].split("?")[0])
            if not target or URL_LIKE.match(target) or "{" in target:
                continue
            there = (folder / target).resolve()
            if there != root and root not in there.parents:
                problems.append(f"work: {rel} links to {target}, which is outside {RESULT}")
            elif suffix != ".md" and not there.exists():  # the links check reports this for .md
                problems.append(f"work: {rel} links to {target}, which does not exist")


def check_indexes(files, problems, fix):
    for folder in NOTE_FOLDERS + ["4_work"]:
        want = index_lines(folder, files, problems, fix)
        rel = f"{folder}/_index.md"
        have = sorted(l.rstrip() for l in read(rel).splitlines() if l.startswith("- ")) if rel in files else None
        if have == want:
            continue
        if fix:
            write(rel, INDEX_HEAD.format(folder) + "".join(l + "\n" for l in want))
            print(f"rewrote {rel}: {len(want)} entries")
            continue
        if have is None:
            problems.append(f"indexes: {rel} is missing")
        for l in want:
            if l not in (have or []):
                problems.append(f"indexes: {rel} lacks the line: {l}")
        for l in (have or []):
            if l not in want:
                problems.append(f"indexes: {rel} has a line with no file behind it: {l}")


def check_copies(files, problems, notes):
    """2_result/ holds the parts and the copies that the brief names, and each copy is the same as its home."""
    homes = {}
    for f in files:
        if f.startswith("3_standards/files/") and (ROOT / f).stat().st_size:
            homes.setdefault(digest(f), f)
    for brief in files:
        if not re.fullmatch(rf"4_work/[^/]+/{re.escape(BRIEF)}", brief):
            continue
        base = brief[:-len(BRIEF)]
        status = front(read(brief)).get("status")
        closed = status in CLOSED
        listed = {}
        for line in body_lines(read(brief)):
            m = COPY.match(line.strip())
            if m and "{" not in line:
                listed[m.group(1)] = m.group(2)
        for copy, home in listed.items():
            if copy not in files or home not in files:
                if not (WS_PATH.match(copy) and WS_PATH.match(home)):  # else the links check reports it
                    problems.append(f"copies: {brief} lists `{copy}` as a copy of `{home}`, and one does not exist")
            elif digest(copy) != digest(home):
                if closed:
                    notes.append(f"note: {copy} is older than its home {home}. The work is closed, so it stays.")
                else:
                    problems.append(f"copies: {copy} is not the same as its home {home}")
        parts = [base + RESULT + name for name in brief_parts(read(brief))]
        for f in files:
            if not f.startswith(base + RESULT) or f in listed:
                continue
            if digest(f) in homes:
                problems.append(f"copies: {f} is a copy of {homes[digest(f)]}, and {brief} does not list it")
            elif f not in parts and status in HAS_RESULT:
                problems.append(f"copies: {f} is in {RESULT} and {brief} does not name it under Parts or Copies")
        for part in parts:
            if part not in files and status in HAS_RESULT:
                problems.append(f"copies: {brief} names the part {part[len(base):]}, and it does not exist")


def check_state(files, problems, notes):
    part = workspace_part(read("AGENTS.md")) if "AGENTS.md" in files else ""
    for field in ("Subject", "Kind"):
        if not re.search(rf"^{field}: \S", part, re.M):
            problems.append(f"state: the last part of AGENTS.md has no '{field}:' line")
    if "STATE.md" not in files:
        problems.append("state: STATE.md is missing")
        return
    text = read("STATE.md")
    if not re.search(r"^Updated: \S", text, re.M):
        problems.append("state: STATE.md has no 'Updated:' line")
    for heading in ("## Now", "## Next", "## Open questions for the owner", "## History"):
        if not re.search(rf"^{re.escape(heading)}\s*$", text, re.M):
            problems.append(f"state: STATE.md has no '{heading}' heading")
    words = len(text.split())
    if words > STATE_MAX:
        notes.append(f"note: STATE.md has {words} words. Keep it under {STATE_MAX}: point to files, do not repeat them.")
    history = len(re.findall(r"^- \d{4}-\d{2}-\d{2} \|", text.split("## History")[-1], re.M))
    if history > HISTORY_MAX:
        notes.append(f"note: STATE.md has {history} history lines. Keep the {HISTORY_MAX} newest.")


def check_asset_files(files, problems):
    for rel in files:
        if not rel.startswith("3_standards/files/"):
            continue
        parts = rel.split("/")[2:]
        if len(parts) < 2:
            problems.append(f"files: {rel} is not inside a folder for its kind")
        elif len(parts) > 3:
            problems.append(f"files: {rel} is more than two levels below 3_standards/files/")
        if any(re.search(r"[A-Z\s]", part) for part in parts):
            problems.append(f"files: {rel} has a capital letter or a space in its name")


def check_keep_out(files, problems):
    rel = "3_standards/keep-out.txt"
    if rel not in files:
        return
    phrases = [l.strip() for l in read(rel).splitlines() if l.strip() and not l.startswith("#")]
    for f in files:
        if not re.match(rf"4_work/[^/]+/{RESULT}", f) or Path(f).suffix.lower() not in TEXT:
            continue
        text = read(f)
        for phrase in phrases:
            if re.search(rf"(?<!\w){re.escape(phrase)}(?!\w)", text, re.I):
                problems.append(f"keep-out: {f} contains '{phrase}'")


def trace(files):
    """List what a built result says exactly and no note says: the part of the fact check a script can do."""
    note_files = [f for f in files if is_note(f, "2_knowledge") or is_note(f, "3_standards")]
    texts = {f: read(f) for f in note_files}
    known = plain("\n".join(texts.values()))
    digits = set(re.findall(r"\d[\d.,]*\d|\d", known))
    for brief in files:
        m = re.fullmatch(rf"4_work/([^/]+)/{re.escape(BRIEF)}", brief)
        if not m or front(read(brief)).get("status") not in ("built", "checked"):
            continue
        base, total, missing = f"4_work/{m.group(1)}/", 0, []
        for f in files:
            suffix = Path(f).suffix.lower()
            if not f.startswith(base + RESULT) or suffix not in TEXT - {".svg"}:
                continue
            text = read(f)
            found = [("colour", c) for c in HEX.findall(text)]
            if suffix in (".html", ".htm"):
                text = re.sub(r"<(script|style)\b.*?</\1>", " ", text, flags=re.S | re.I)
                text = html.unescape(re.sub(r"<[^>]+>", "\n", text))
            if suffix in (".md", ".txt", ".html", ".htm"):
                text = MD_LINK.sub(lambda k: " " + k.group(0) if URL_LIKE.match(k.group(1)) else " ", text)
                found += [("address", a.rstrip(".,;:")) for a in ADDRESS.findall(text)]
                words = ADDRESS.sub(" ", text)
                lines = re.sub("[“”„«»]", '"', words).splitlines()
                found += [("text", q) for l in lines for q in QUOTED.findall(l)]
                bare = "\n".join(re.sub(r"^\s*(?:#+\s*)?\d+[.)]\s|^\|\s*\d+\s*\|", " ", l) for l in lines)
                bare = re.sub(r"`[^`]*\.[a-z]{2,4}`", " ", HEX.sub(" ", bare))  # a file name is not a number
                found += [("number", n.strip()) for n in NUMBER.findall(bare)]
            for what, value in dict.fromkeys(found):
                total += 1
                if what == "number" and re.search(r"[%$€£]", value):
                    ok = re.search(rf"(?<![\d.,]){re.escape(re.sub(r'\s', '', value))}(?!\d)", known.replace(" %", "%"))
                elif what == "number":
                    ok = value in digits or (value.startswith("0.") and re.search(rf"(?<!\d){re.escape(value[1:])}(?!\d)", known))
                else:
                    ok = plain(value).rstrip("/.") in known
                if not ok:
                    missing.append((f[len(base + RESULT):], what, value))
        for name, what, value in missing:
            print(f"not in a note: {name}: {what}: {value[:120]}")
        print(f"trace of {base}: {total} exact texts, numbers, colours and addresses compared, {len(missing)} in no note")
        used = [f for f in note_files if f"`{f}`" in read(brief)]
        for f in used:
            marks = [k.group(2) for l in note_lines(texts[f]) for k in [FACT.match(l.rstrip())] if k]
            print(f"  {f}: {marks.count('unconfirmed')} of {len(marks)} lines are unconfirmed")


def note_long_notes(files, notes):
    for rel in files:
        if is_note(rel, "2_knowledge"):
            words = len(read(rel).split())
            if words > SPLIT_AT:
                notes.append(f"note: {rel} has {words} words. Split it by topic, unless it is a list.")


def main():
    args = set(sys.argv[1:])
    fix = "--fix" in args
    files = all_files()
    if "--seal" in args:
        lines = [f"{digest(rel)}  {rel}\n" for rel in preset_set(files)]
        write(SEAL, "".join(lines))
        print(f"sealed {len(lines)} pre-set files")
        return
    if "--trace" in args:
        trace(files)
        return
    problems, notes = [], []
    check_preset(files, problems)
    check_map(files, problems)
    check_links(files, problems)
    check_sources(files, problems, fix)
    check_facts(files, problems)
    check_quotes(files, problems)
    check_indexes(files, problems, fix)
    check_copies(files, problems, notes)
    check_state(files, problems, notes)
    check_asset_files(files, problems)
    check_keep_out(files, problems)
    note_long_notes(files, notes)
    for line in notes + problems:
        print(line)
    print(f"{len(files)} files checked, {len(problems)} problems")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
