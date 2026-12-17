// Puts the empty template in the program. Its one home is ../workspace-template.
use std::{env, fs, path::Path};

const SKIP: [&str; 5] = [".git", "__pycache__", ".DS_Store", "Thumbs.db", "desktop.ini"];

fn walk(dir: &Path, root: &Path, list: &mut Vec<(String, String)>) {
    println!("cargo:rerun-if-changed={}", dir.display());
    for entry in fs::read_dir(dir).expect("the template folder is missing") {
        let path = entry.unwrap().path();
        if SKIP.contains(&path.file_name().unwrap().to_str().unwrap()) {
            continue;
        }
        if path.is_dir() {
            assert!(fs::read_dir(&path).unwrap().next().is_some(), "empty folder in the template: {}", path.display());
            walk(&path, root, list);
        } else {
            println!("cargo:rerun-if-changed={}", path.display());
            let name = path.strip_prefix(root).unwrap().to_str().unwrap().replace('\\', "/");
            list.push((name, path.to_str().unwrap().to_owned()));
        }
    }
}

fn main() {
    let root = Path::new(&env::var("CARGO_MANIFEST_DIR").unwrap()).join("..").join("workspace-template");
    let mut list = Vec::new();
    walk(&root, &root, &mut list);
    list.sort();
    let mut code = String::from("pub static FILES: &[File] = &[\n");
    for (name, path) in list {
        code += &format!("    ({name:?}, include_bytes!({path:?})),\n");
    }
    code += "];\n";
    fs::write(Path::new(&env::var("OUT_DIR").unwrap()).join("template.rs"), code).unwrap();
    tauri_build::build();
}
