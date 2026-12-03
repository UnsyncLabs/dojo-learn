// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

use std::{
    fs, io,
    path::Path,
    sync::mpsc::Sender,
    thread,
    time::{Duration, SystemTime},
};

use serde::Deserialize;
use tauri::{AppHandle, Manager};
use tauri_plugin_dialog::{DialogExt, MessageDialogButtons, MessageDialogKind};
use tauri_plugin_updater::UpdaterExt;

use super::{APP_HOST, DRAFT_FLUSH_GRACE, ServerEvent, WINDOW, request_draft_flush, stop_server};

const CHECK_INTERVAL: Duration = Duration::from_secs(24 * 60 * 60);

#[derive(Deserialize)]
struct Profile {
    idioma: String,
    buscar_actualizaciones: bool,
}

async fn profile(port: u16) -> reqwest::Result<Profile> {
    reqwest::Client::builder()
        .no_proxy()
        .redirect(reqwest::redirect::Policy::none())
        .timeout(Duration::from_secs(3))
        .build()?
        .get(format!("http://{APP_HOST}:{port}/api/perfil"))
        .send()
        .await?
        .error_for_status()?
        .json()
        .await
}

fn claim_check(folder: &Path) -> io::Result<bool> {
    let marker = folder.join("updater-checked");
    match fs::metadata(&marker) {
        Ok(meta) => {
            if SystemTime::now()
                .duration_since(meta.modified()?)
                .unwrap_or_default()
                < CHECK_INTERVAL
            {
                return Ok(false);
            }
        }
        Err(error) if error.kind() == io::ErrorKind::NotFound => {}
        Err(error) => return Err(error),
    }
    fs::create_dir_all(folder)?;
    fs::write(marker, b"")?;
    Ok(true)
}

fn check(
    app: &AppHandle,
    port: u16,
    events: &Sender<ServerEvent>,
) -> Result<(), Box<dyn std::error::Error>> {
    let preferences = tauri::async_runtime::block_on(profile(port))?;
    if !preferences.buscar_actualizaciones || !claim_check(&app.path().app_local_data_dir()?)? {
        return Ok(());
    }

    let updater = app
        .updater_builder()
        .timeout(Duration::from_secs(15))
        .build()?;
    let Some(mut update) = tauri::async_runtime::block_on(updater.check())? else {
        return Ok(());
    };
    let preferences = tauri::async_runtime::block_on(profile(port))?;
    let Some(window) = app.get_webview_window(WINDOW) else {
        return Ok(());
    };
    if !preferences.buscar_actualizaciones {
        return Ok(());
    }
    let english = preferences.idioma == "en";
    let (message, apply, later, failure) = if english {
        (
            format!("A new version is available ({}).", update.version),
            "Update and restart",
            "Later",
            "Dojo could not install the update.",
        )
    } else {
        (
            format!("Hay una versión nueva ({}).", update.version),
            "Actualizar y reiniciar",
            "Más tarde",
            "Dojo no pudo instalar la actualización.",
        )
    };
    if !app
        .dialog()
        .message(message)
        .title("Dojo")
        .parent(&window)
        .buttons(MessageDialogButtons::OkCancelCustom(
            apply.into(),
            later.into(),
        ))
        .blocking_show()
    {
        return Ok(());
    }

    update.timeout = Some(Duration::from_secs(180));
    let bytes = match tauri::async_runtime::block_on(update.download(|_, _| {}, || {})) {
        Ok(bytes) => bytes,
        Err(error) => {
            app.dialog()
                .message(failure)
                .title("Dojo")
                .parent(&window)
                .kind(MessageDialogKind::Error)
                .blocking_show();
            return Err(error.into());
        }
    };
    if app.get_webview_window(WINDOW).is_none() {
        return Ok(());
    }
    // Ask the editor to flush while the sidecar is still accepting requests.
    request_draft_flush(&window);
    thread::sleep(DRAFT_FLUSH_GRACE);
    stop_server(app, events);
    if let Err(error) = update.install(bytes) {
        eprintln!("Dojo could not install its update: {error}");
        app.dialog()
            .message(failure)
            .title("Dojo")
            .parent(&window)
            .kind(MessageDialogKind::Error)
            .blocking_show();
    }
    // The Windows installer launches the app itself. On Linux and macOS,
    // restart through Tauri after installation (or recover the sidecar on error).
    app.request_restart();
    Ok(())
}

pub(super) fn schedule(app: AppHandle, port: u16, events: Sender<ServerEvent>) {
    if cfg!(debug_assertions) {
        return;
    }
    #[cfg(target_os = "linux")]
    if app.env().appimage.is_none() {
        return;
    }
    thread::spawn(move || {
        thread::sleep(Duration::from_secs(3));
        if let Err(error) = check(&app, port, &events) {
            eprintln!("Dojo could not check for an update: {error}");
        }
    });
}
