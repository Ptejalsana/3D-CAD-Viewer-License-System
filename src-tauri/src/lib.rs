use tauri_plugin_shell::ShellExt;
use tauri_plugin_shell::process::CommandEvent;
use tauri::Manager;

pub fn kill_all_backend_processes() {
    #[cfg(target_os = "windows")]
    {
        use std::os::windows::process::CommandExt;
        const CREATE_NO_WINDOW: u32 = 0x08000000;
        
        let _ = std::process::Command::new("taskkill")
            .args(["/F", "/T", "/IM", "3d-model-viewer-backend-x86_64-pc-windows-msvc.exe"])
            .creation_flags(CREATE_NO_WINDOW)
            .output();

        let _ = std::process::Command::new("taskkill")
            .args(["/F", "/T", "/IM", "3d-model-viewer-backend-x86_64-pc-windows-gnu.exe"])
            .creation_flags(CREATE_NO_WINDOW)
            .output();

        let _ = std::process::Command::new("taskkill")
            .args(["/F", "/T", "/IM", "3d-model-viewer-backend.exe"])
            .creation_flags(CREATE_NO_WINDOW)
            .output();
    }
}

struct BackendProcess(std::sync::Mutex<Option<tauri_plugin_shell::process::CommandChild>>);

impl Drop for BackendProcess {
    fn drop(&mut self) {
        if let Ok(mut child_opt) = self.0.lock() {
            if let Some(child) = child_opt.take() {
                let pid = child.pid();
                #[cfg(target_os = "windows")]
                {
                    use std::os::windows::process::CommandExt;
                    const CREATE_NO_WINDOW: u32 = 0x08000000;
                    let _ = std::process::Command::new("taskkill")
                        .args(["/F", "/T", "/PID", &pid.to_string()])
                        .creation_flags(CREATE_NO_WINDOW)
                        .output();
                }
                let _ = child.kill();
            }
        }
        kill_all_backend_processes();
    }
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    // 1. Ensure any orphan backend process from a previous run/crash is killed on startup
    // so the COM port and HTTP port are completely free.
    kill_all_backend_processes();

    let app = tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .on_window_event(|window, event| {
            if let tauri::WindowEvent::CloseRequested { .. } | tauri::WindowEvent::Destroyed = event {
                // Force kill backend service process tree when UI window is closed
                kill_all_backend_processes();
                let app_handle = window.app_handle().clone();
                app_handle.exit(0);
            }
        })
        .setup(|app| {
            if cfg!(debug_assertions) {
                app.handle().plugin(
                    tauri_plugin_log::Builder::default()
                        .level(log::LevelFilter::Info)
                        .build(),
                )?;
            }

            let sidecar_command = app.shell().sidecar("3d-model-viewer-backend").unwrap();
            let (mut rx, child) = sidecar_command
                .spawn()
                .expect("Failed to spawn sidecar");

            // Spawn async task to continuously read from stdout/stderr
            // This is crucial to prevent the pipe buffer from filling up and blocking the Python backend
            tauri::async_runtime::spawn(async move {
                while let Some(event) = rx.recv().await {
                    match event {
                        CommandEvent::Stdout(_) | CommandEvent::Stderr(_) => {
                            // Drop the bytes so Python's stdout doesn't block when full
                        }
                        _ => {}
                    }
                }
            });

            // Manage the child process lifecycle so it is killed when Tauri exits
            app.manage(BackendProcess(std::sync::Mutex::new(Some(child))));

            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("error while building tauri application");

    app.run(|_app_handle, event| match event {
        tauri::RunEvent::ExitRequested { .. } | tauri::RunEvent::Exit => {
            kill_all_backend_processes();
        }
        _ => {}
    });
}


