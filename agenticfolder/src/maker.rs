// Checks the name and the place, and makes the folder. It never writes over a file or a folder.
use serde::Serialize;
use std::{
    fs,
    io::{self, ErrorKind, Write},
    path::{Path, PathBuf},
};

pub type File = (&'static str, &'static [u8]);
include!(concat!(env!("OUT_DIR"), "/template.rs"));

/// A message for the window, and the field that it is about.
#[derive(Debug, Serialize, PartialEq)]
pub struct Stop {
    pub field: &'static str,
    pub text: String,
}
fn stop(field: &'static str, text: &str) -> Stop {
    Stop { field, text: text.to_owned() }
}
fn there(path: &Path) -> Stop {
    let what = if path.is_dir() { "folder" } else { "file" };
    stop("name", &format!("A {what} with this name is already there. Change the name or choose a different place."))
}
fn no_place() -> Stop {
    stop("place", "This place does not exist. Choose a different place.")
}
fn refused() -> Stop {
    stop("place", "Windows does not let this program write there. Choose a different place.")
}

/// The place as a person writes it: with or without quotes, "/" or a last "\".
pub fn clean_place(place: &str) -> String {
    let mut p = place.trim().trim_matches('"').trim().replace('/', "\\");
    while p.ends_with('\\') && p.len() > 1 {
        p.pop();
    }
    if p.ends_with(':') {
        p.push('\\');
    }
    p
}

pub fn full_path(name: &str, place: &str) -> PathBuf {
    // "format" and not "join", because a name such as "D:" must not change the place
    PathBuf::from(format!("{}\\{}", clean_place(place).trim_end_matches('\\'), name.trim()))
}

fn kept_by_windows(name: &str) -> bool {
    let base = name.split('.').next().unwrap_or("").trim_end().to_uppercase();
    let numbered = |p: &str| base.strip_prefix(p).is_some_and(|n| n.chars().count() == 1 && "123456789\u{b9}\u{b2}\u{b3}".contains(n));
    matches!(base.as_str(), "CON" | "PRN" | "AUX" | "NUL" | "CONIN$" | "CONOUT$") || numbered("COM") || numbered("LPT")
}

pub fn problem(name: &str, place: &str) -> Option<Stop> {
    let name = name.trim();
    if name.chars().any(|c| c < ' ' || "\\/:*?\"<>|".contains(c)) {
        return Some(stop("name", "A folder name cannot have these signs:\n\\ / : * ? \" < > |"));
    }
    if name.ends_with('.') {
        return Some(stop("name", "A folder name cannot end with a dot."));
    }
    if kept_by_windows(name) {
        return Some(stop("name", "Windows keeps this name for itself. Change the name."));
    }
    let place = clean_place(place);
    if !place.is_empty() && !(Path::new(&place).is_absolute() && Path::new(&place).is_dir()) {
        return Some(no_place());
    }
    if name.is_empty() || place.is_empty() {
        return None;
    }
    let full = full_path(name, &place);
    let longest = FILES.iter().map(|f| f.0.len()).max().unwrap_or(0);
    let size = |s: &str| s.encode_utf16().count();
    if size(name) > 255 || size(&full.to_string_lossy()) + 1 + longest > 259 {
        return Some(stop("name", "The full name is too long for Windows. Make the name shorter or choose a different place."));
    }
    if fs::symlink_metadata(&full).is_ok() {
        return Some(there(&full));
    }
    None
}

fn write_all(full: &Path, files: &[File], made: &mut Vec<PathBuf>) -> io::Result<()> {
    for (name, bytes) in files {
        let path = full.join(name.replace('/', "\\"));
        let mut dirs: Vec<&Path> = path.ancestors().skip(1).take_while(|d| *d != full).collect();
        dirs.reverse();
        for dir in dirs {
            if !dir.is_dir() {
                fs::create_dir(dir)?;
                made.push(dir.to_owned());
            }
        }
        let mut file = fs::OpenOptions::new().write(true).create_new(true).open(&path)?;
        made.push(path);
        file.write_all(bytes)?;
        file.sync_all()?;
    }
    for (name, bytes) in files {
        if fs::read(full.join(name.replace('/', "\\")))? != *bytes {
            return Err(io::Error::new(ErrorKind::InvalidData, "a file is not the same as its original"));
        }
    }
    Ok(())
}

/// Makes the folder and reads each file again. After an error it deletes only what it made itself.
fn make_with(full: &Path, files: &[File]) -> Result<(), Stop> {
    let place_is_there = full.parent().is_some_and(Path::is_dir);
    let mut made = Vec::new();
    let result = fs::create_dir(full).and_then(|()| {
        made.push(full.to_owned());
        write_all(full, files, &mut made)
    });
    let Err(error) = result else { return Ok(()) };
    for path in made.iter().rev() {
        let _ = if path.is_dir() { fs::remove_dir(path) } else { fs::remove_file(path) };
    }
    if !made.is_empty() && full.exists() {
        return Err(stop("place", &format!("Windows stopped the work. A part of the folder is still there:\n{}", full.display())));
    }
    Err(match error.kind() {
        ErrorKind::AlreadyExists => there(full),
        ErrorKind::PermissionDenied | ErrorKind::ReadOnlyFilesystem => refused(),
        // the folder protection of Windows answers "not found" for a place that exists
        ErrorKind::NotFound if place_is_there => refused(),
        ErrorKind::NotFound => no_place(),
        ErrorKind::StorageFull | ErrorKind::QuotaExceeded => stop("place", "The disk is full. Choose a different place."),
        _ => stop("place", "Windows stopped the work, so there is no new folder. Choose a different place."),
    })
}

pub fn make(name: &str, place: &str) -> Result<PathBuf, Stop> {
    if let Some(stop) = problem(name, place) {
        return Err(stop);
    }
    if name.trim().is_empty() {
        return Err(stop("name", "Write a name."));
    }
    if clean_place(place).is_empty() {
        return Err(no_place());
    }
    let full = full_path(name, place);
    make_with(&full, FILES)?;
    Ok(full)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn room(name: &str) -> PathBuf {
        let dir = std::env::temp_dir().join(format!("agenticfolder-test-{}-{name}", std::process::id()));
        fs::create_dir(&dir).unwrap();
        dir
    }
    fn field(name: &str, place: &str) -> Option<&'static str> {
        problem(name, place).map(|s| s.field)
    }

    #[test]
    fn makes_every_file_and_never_writes_over() {
        let dir = room("make");
        let place = dir.to_str().unwrap();
        let full = make(" Chess Club ", place).unwrap();
        assert_eq!(full, dir.join("Chess Club"));
        assert!(FILES.len() >= 40);
        for (name, bytes) in FILES {
            assert_eq!(fs::read(full.join(name)).unwrap(), *bytes);
        }
        fs::write(full.join("STATE.md"), "mine").unwrap();
        assert_eq!(make("chess club", place).unwrap_err(), there(&full));
        assert_eq!(make_with(&full, FILES).unwrap_err(), there(&full));
        assert_eq!(fs::read(full.join("STATE.md")).unwrap(), b"mine");
        fs::remove_dir_all(dir).unwrap();
    }

    #[test]
    fn leaves_nothing_after_an_error() {
        let dir = room("undo");
        let full = dir.join("Half");
        let bad: &[File] = &[("a/b/one.md", b"1"), ("two.md", b"2"), ("a/not?allowed.md", b"3")];
        assert!(make_with(&full, bad).is_err());
        assert!(!full.exists());
        assert_eq!(fs::read_dir(&dir).unwrap().count(), 0);
        fs::remove_dir_all(dir).unwrap();
    }

    #[test]
    fn finds_wrong_names_and_places() {
        let dir = room("check");
        let place = dir.to_str().unwrap();
        for bad in ["a?b", "a/b", "a\\b", "..", "name.", "CON", "nul.txt", "com1", "LPT9", "D:", &"x".repeat(256)] {
            assert_eq!(field(bad, place), Some("name"), "{bad}");
        }
        for good in ["Chess Club", "Console", "com", "COM10", "caf\u{e9} \u{65e5}\u{672c}", "a.b", "it's, 100% & more", ""] {
            assert_eq!(field(good, place), None, "{good}");
        }
        for bad in ["Z:\\no\\such place", "Documents", "..", "\\"] {
            assert_eq!(field("Chess", bad), Some("place"), "{bad}");
        }
        assert_eq!(field("Chess", &format!("\"{place}\\\"")), None);
        assert_eq!(field("Chess", &place.replace('\\', "/")), None);
        assert_eq!(full_path("Chess", "D:"), PathBuf::from("D:\\Chess"));
        assert_eq!(full_path("Chess", "D:\\"), PathBuf::from("D:\\Chess"));
        fs::write(dir.join("notes"), "").unwrap();
        assert!(problem("notes", place).unwrap().text.starts_with("A file"));
        fs::remove_dir_all(dir).unwrap();
    }
}
