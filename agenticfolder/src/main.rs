// agenticfolder: one window that makes a ready, empty knowledge base folder.
#![windows_subsystem = "windows"]

mod maker;

use maker::Stop;
use serde::Serialize;
use std::{path::PathBuf, ptr::null_mut, sync::Mutex, sync::atomic::{AtomicBool, Ordering}};
use tauri::{Manager, State, WebviewWindow, WindowEvent, webview::PageLoadEvent};
use tauri_plugin_dialog::DialogExt;
use windows_sys::Win32::UI::{Shell::ShellExecuteW, WindowsAndMessaging::{MB_ICONINFORMATION, MessageBoxW, SW_SHOWNORMAL}};

/// True while the program writes files. The window does not close in this time.
static WRITING: AtomicBool = AtomicBool::new(false);
/// The last folder that this program made. "Open folder" opens this one and no other.
#[derive(Default)]
struct Made(Mutex<Option<PathBuf>>);

#[derive(Serialize)]
struct Look {
    full: String,
    stop: Option<Stop>,
}

fn wide(text: &str) -> Vec<u16> {
    text.encode_utf16().chain([0]).collect()
}

#[tauri::command]
fn documents(app: tauri::AppHandle) -> String {
    app.path().document_dir().map(|p| p.display().to_string()).unwrap_or_default()
}

#[tauri::command(async)]
fn look(name: &str, place: &str) -> Look {
    Look { full: maker::full_path(name, place).display().to_string(), stop: maker::problem(name, place) }
}

#[tauri::command(async)]
fn create(name: &str, place: &str, made: State<Made>) -> Result<String, Stop> {
    WRITING.store(true, Ordering::SeqCst);
    let result = maker::make(name, place);
    WRITING.store(false, Ordering::SeqCst);
    let full = result?;
    let text = full.display().to_string();
    *made.0.lock().unwrap() = Some(full);
    Ok(text)
}

#[tauri::command(async)]
fn choose(window: WebviewWindow, place: &str) -> Option<String> {
    let mut dialog = window.dialog().file().set_parent(&window).set_title("Put the new folder in");
    let start = PathBuf::from(maker::clean_place(place));
    if start.is_dir() {
        dialog = dialog.set_directory(start);
    }
    Some(dialog.blocking_pick_folder()?.into_path().ok()?.display().to_string())
}

/// Opens the folder in Windows. False: the folder is not there now.
#[tauri::command]
fn open_folder(made: State<Made>) -> bool {
    let Some(path) = made.0.lock().unwrap().clone().filter(|p| p.is_dir()) else { return false };
    // the last "\" makes sure that Windows opens the folder and not a program with the same name
    let (verb, path) = (wide("open"), wide(&format!("{}\\", path.display())));
    let answer = unsafe { ShellExecuteW(null_mut(), verb.as_ptr(), path.as_ptr(), null_mut(), null_mut(), SW_SHOWNORMAL) };
    answer as isize > 32
}

fn main() {
    if tauri::webview_version().is_err() {
        let text = wide("This program needs Microsoft Edge WebView2. Windows 11 has it. For Windows 10, get it from Microsoft and start this program again.");
        unsafe { MessageBoxW(null_mut(), text.as_ptr(), wide("agenticfolder").as_ptr(), MB_ICONINFORMATION) };
        return;
    }
    tauri::Builder::default()
        .plugin(tauri_plugin_dialog::init())
        .manage(Made::default())
        .invoke_handler(tauri::generate_handler![documents, look, create, choose, open_folder])
        .on_page_load(|webview, load| {
            if load.event() == PageLoadEvent::Finished {
                let _ = webview.window().show();
                let _ = webview.set_focus();
            }
        })
        .on_window_event(|_, event| {
            if let WindowEvent::CloseRequested { api, .. } = event
                && WRITING.load(Ordering::SeqCst)
            {
                api.prevent_close();
            }
        })
        .run(tauri::generate_context!())
        .expect("the window did not start");
}
