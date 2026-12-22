// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)

#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

mod updates;

use std::{
    io::{self, BufRead, BufReader},
    process::{Child, Command, Stdio},
    sync::{
        atomic::{AtomicU16, Ordering},
        mpsc::{self, Receiver, Sender},
        Arc, Mutex,
    },
    thread,
    time::{Duration, Instant},
};
use tauri::{
    webview::NewWindowResponse, AppHandle, Manager, RunEvent, Url, WebviewUrl,
    WebviewWindow, WebviewWindowBuilder, WindowEvent,
};

const WINDOW: &str = "dojo";
// A first start can be slow while an antivirus scans the server.
const START_TIMEOUT: Duration = Duration::from_secs(90);
const STOP_TIMEOUT: Duration = Duration::from_secs(3);
const DRAFT_FLUSH_GRACE: Duration = Duration::from_millis(350);
const RUNNER_PATH: &str = "/runner/runner.html";
// Book PDF viewer frame (PDF.js on the runner origin).
const PDF_VIEW_PATH: &str = "/runner/pdf-view.html";
const APP_HOST: &str = "127.0.0.1";

#[cfg(windows)]
const SHELL_ORIGIN: &str = "http://tauri.localhost";
#[cfg(not(windows))]
const SHELL_ORIGIN: &str = "tauri://localhost";

enum ServerEvent {
    Ready(u16),
    Closed,
    Stop,
}

#[cfg(windows)]
fn sidecar_path(app: &AppHandle) -> io::Result<std::path::PathBuf> {
    // Windows installs the server as a folder (tauri.windows.conf.json), so it
    // starts without unpacking itself into the temporary folder first.
    let resources = app.path().resource_dir().map_err(io::Error::other)?;
    // 0.5.1 and older installed a one-file server next to Dojo.exe. An NSIS
    // update leaves it behind; a per-machine install may not let us remove it.
    if let Ok(executable) = tauri::utils::platform::current_exe() {
        let _ = std::fs::remove_file(executable.with_file_name("dojo-servidor.exe"));
    }
    Ok(resources.join("servidor").join("dojo-servidor.exe"))
}

#[cfg(not(windows))]
fn sidecar_path(_app: &AppHandle) -> io::Result<std::path::PathBuf> {
    Ok(tauri::utils::platform::current_exe()?.with_file_name("dojo-servidor"))
}

fn launch_sidecar(app: &AppHandle, events: Sender<ServerEvent>) -> io::Result<Child> {
    let mut command = Command::new(sidecar_path(app)?);
    command
        .args(["--desktop-parent", "--no-browser", "--port", "0"])
        .env("DOJO_DESKTOP", "1")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::inherit());

    #[cfg(unix)]
    {
        use std::os::unix::process::CommandExt;
        command.process_group(0);
    }
    #[cfg(windows)]
    {
        use std::os::windows::process::CommandExt;
        const CREATE_NO_WINDOW: u32 = 0x08000000;
        command.creation_flags(CREATE_NO_WINDOW);
    }

    let mut child = command.spawn()?;
    let stdout = child.stdout.take().expect("sidecar stdout is piped");
    thread::spawn(move || {
        let mut stdout = BufReader::new(stdout);
        let mut line = String::new();
        while stdout.read_line(&mut line).is_ok_and(|count| count > 0) {
            if let Some(port) = line
                .trim_end_matches(['\r', '\n'])
                .strip_prefix("DOJO_PORT=")
            {
                if let Ok(port @ 1..) = port.parse::<u16>() {
                    let _ = events.send(ServerEvent::Ready(port));
                    break;
                }
            }
            line.clear();
        }
        let _ = io::copy(&mut stdout, &mut io::sink());
        let _ = events.send(ServerEvent::Closed);
    });
    Ok(child)
}

fn stop_sidecar(mut child: Child) {
    // Let Uvicorn finish its shutdown and the PyInstaller bootloader clean up.
    drop(child.stdin.take());
    let deadline = Instant::now() + STOP_TIMEOUT;
    while matches!(child.try_wait(), Ok(None)) && Instant::now() < deadline {
        thread::sleep(Duration::from_millis(25));
    }
    if matches!(child.try_wait(), Ok(Some(_))) {
        return;
    }

    // The onefile bootloader and its Python child share the process group.
    #[cfg(unix)]
    // SAFETY: a negative PID passed to kill selects the child's process group.
    unsafe {
        libc::kill(-(child.id() as i32), libc::SIGKILL);
    }
    #[cfg(windows)]
    {
        use std::{os::windows::process::CommandExt, path::PathBuf};

        if let Some(root) = std::env::var_os("SystemRoot") {
            let _ = Command::new(PathBuf::from(root).join("System32/taskkill.exe"))
                .args(["/PID", &child.id().to_string(), "/T", "/F"])
                .creation_flags(0x08000000)
                .stdin(Stdio::null())
                .stdout(Stdio::null())
                .stderr(Stdio::null())
                .status();
        }
    }
    let _ = child.kill();
    let _ = child.wait();
}

fn navigate(app: &AppHandle, url: Url) {
    let handle = app.clone();
    let _ = app.run_on_main_thread(move || {
        if let Some(window) = handle.get_webview_window(WINDOW) {
            if let Err(error) = window.navigate(url) {
                eprintln!("Dojo navigation failed: {error}");
                let _ = window.navigate(error_url(StartFailure::Navigation));
            }
        }
    });
}

/// Why the server is not available, shown on the error page so a user can
/// tell an antivirus block from a slow start or a crash.
#[derive(Clone, Copy)]
enum StartFailure {
    Blocked,
    Exited,
    Timeout,
    Stopped,
    Navigation,
}

impl StartFailure {
    fn code(self) -> &'static str {
        match self {
            Self::Blocked => "blocked",
            Self::Exited => "exited",
            Self::Timeout => "timeout",
            Self::Stopped => "stopped",
            Self::Navigation => "navigation",
        }
    }
}

fn error_url(failure: StartFailure) -> Url {
    format!("{SHELL_ORIGIN}/error.html?reason={}", failure.code())
        .parse()
        .unwrap()
}

fn serve(
    app: AppHandle,
    events: Sender<ServerEvent>,
    incoming: Receiver<ServerEvent>,
    allowed_port: Arc<AtomicU16>,
) {
    let child = match launch_sidecar(&app, events.clone()) {
        Ok(child) => child,
        Err(error) => {
            eprintln!("Dojo sidecar could not launch: {error}");
            navigate(&app, error_url(StartFailure::Blocked));
            return;
        }
    };
    match incoming.recv_timeout(START_TIMEOUT) {
        Ok(ServerEvent::Ready(port)) => {
            allowed_port.store(port, Ordering::Release);
            navigate(&app, format!("http://{APP_HOST}:{port}/").parse().unwrap());
            updates::schedule(app.clone(), port, events);
            if !matches!(incoming.recv(), Ok(ServerEvent::Stop)) {
                allowed_port.store(0, Ordering::Release);
                navigate(&app, error_url(StartFailure::Stopped));
            }
        }
        Ok(ServerEvent::Stop) => (),
        Ok(ServerEvent::Closed) => navigate(&app, error_url(StartFailure::Exited)),
        Err(_) => navigate(&app, error_url(StartFailure::Timeout)),
    }
    stop_sidecar(child);
}

fn stop_server(app: &AppHandle, events: &Sender<ServerEvent>) {
    let _ = events.send(ServerEvent::Stop);
    let worker = app.state::<Mutex<Option<thread::JoinHandle<()>>>>();
    let running = worker.lock().unwrap().take();
    if let Some(thread) = running {
        let _ = thread.join();
    }
}

fn request_draft_flush(window: &WebviewWindow) {
    let _ = window.set_closable(false);
    let _ = window.eval("window.dispatchEvent(new Event('dojo-flush-drafts'))");
}

fn same_origin(url: &Url, host: &str, port: u16) -> bool {
    port != 0
        && url.scheme() == "http"
        && url.host_str() == Some(host)
        && url.port_or_known_default() == Some(port)
        && url.username().is_empty()
        && url.password().is_none()
}

fn shell_page(url: &Url) -> bool {
    // Windows serves the bundled pages under an HTTP(S) protocol alias.
    // The error page carries its reason in the query string.
    let mut page = url.clone();
    if page.path() == "/error.html" {
        page.set_query(None);
    }
    ["", "/", "/index.html", "/error.html"]
        .iter()
        .any(|path| page.as_str() == format!("{SHELL_ORIGIN}{path}"))
}

fn open_external(url: &Url) {
    if matches!(url.scheme(), "https" | "http")
        && url.host_str().is_some()
        && url.username().is_empty()
        && url.password().is_none()
    {
        if let Err(error) = tauri_plugin_opener::open_url(url.as_str(), None::<&str>) {
            eprintln!("Dojo could not open the system browser: {error}");
        }
    }
}

fn main() {
    // The updater and the profile request use rustls; pick its crypto provider once.
    let _ = rustls::crypto::ring::default_provider().install_default();
    let (events, incoming) = mpsc::channel();
    let worker_events = events.clone();
    tauri::Builder::default()
        .plugin(tauri_plugin_single_instance::init(|app, _, _| {
            if let Some(window) = app.get_webview_window(WINDOW) {
                let _ = window.unminimize();
                let _ = window.set_focus();
            }
        }))
        .plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_process::init())
        .plugin(tauri_plugin_updater::Builder::new().build())
        .setup(move |app| {
            let port = Arc::new(AtomicU16::new(0));
            let navigation_port = Arc::clone(&port);
            let new_window_port = Arc::clone(&port);
            WebviewWindowBuilder::new(app, WINDOW, WebviewUrl::App("index.html".into()))
                .title("Dojo")
                .inner_size(1200.0, 800.0)
                .on_navigation(move |url| {
                    let port = navigation_port.load(Ordering::Acquire);
                    if shell_page(url) || same_origin(url, APP_HOST, port) {
                        return true;
                    }
                    // WebKit reports iframe requests through this URL-only hook too.
                    if same_origin(url, "localhost", port) {
                        return url.path().starts_with("/book/")
                            || url.path() == PDF_VIEW_PATH
                            || (url.path() == RUNNER_PATH
                                && (!cfg!(windows)
                                    || url.fragment().is_some_and(|hash| {
                                        hash.starts_with("cpp=") || hash.starts_with("java=")
                                    })));
                    }
                    open_external(url);
                    false
                })
                .initialization_script(
                    r#"if (window === window.top && location.protocol === "http:" &&
                          location.hostname === "localhost" &&
                          (location.pathname === "/runner/runner.html" || location.pathname === "/runner/pdf-view.html")) {
                        location.replace("http://127.0.0.1:" + (location.port || "80") + "/");
                    }"#,
                )
                .on_new_window(move |url, _| {
                    let port = new_window_port.load(Ordering::Acquire);
                    if !shell_page(&url)
                        && !same_origin(&url, APP_HOST, port)
                        && !same_origin(&url, "localhost", port)
                    {
                        open_external(&url);
                    }
                    NewWindowResponse::Deny
                })
                .build()?;
            let handle = app.handle().clone();
            let worker = thread::spawn(move || serve(handle, worker_events, incoming, port));
            app.manage(Mutex::new(Some(worker)));
            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("could not initialize Dojo")
        .run(move |app, event| match event {
            RunEvent::WindowEvent {
                label,
                event: WindowEvent::CloseRequested { api, .. },
                ..
            } if label == WINDOW => {
                if let Some(window) = app.get_webview_window(WINDOW) {
                    api.prevent_close();
                    request_draft_flush(&window);
                    // Destroying the window from this thread left the app running on
                    // Linux; Dojo has one window, so exit the app after the flush.
                    let app = app.clone();
                    thread::spawn(move || {
                        thread::sleep(DRAFT_FLUSH_GRACE);
                        app.exit(0);
                    });
                }
            }
            RunEvent::WindowEvent {
                label,
                event: WindowEvent::Destroyed,
                ..
            } if label == WINDOW => {
                let _ = events.send(ServerEvent::Stop);
            }
            RunEvent::Exit => stop_server(app, &events),
            _ => (),
        });
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn error_page_with_a_reason_is_a_shell_page() {
        for failure in [
            StartFailure::Blocked,
            StartFailure::Exited,
            StartFailure::Timeout,
            StartFailure::Stopped,
            StartFailure::Navigation,
        ] {
            assert!(shell_page(&error_url(failure)));
        }
    }

    #[test]
    fn other_pages_with_a_query_are_not_shell_pages() {
        let page = format!("{SHELL_ORIGIN}/index.html?reason=blocked");
        assert!(!shell_page(&page.parse().unwrap()));
        let other = format!("{SHELL_ORIGIN}/other.html?reason=blocked");
        assert!(!shell_page(&other.parse().unwrap()));
    }
}
