const { app, BrowserWindow, dialog, shell, ipcMain, Menu } = require('electron');
const path = require('path');
const fs = require('fs');
const http = require('http');
const { spawn, exec } = require('child_process');

// Completely disable default electron menu ("File Edit View Window Help")
Menu.setApplicationMenu(null);

if (app && typeof app.setName === 'function') {
  app.setName('3D Model Viewer');
}

process.on('uncaughtException', (err) => {
  try {
    if (app && typeof app.getPath === 'function') {
      const p = path.join(app.getPath('userData'), 'crash.txt');
      fs.writeFileSync(p, err.stack || String(err));
    }
  } catch (e) {}
});

let mainWindow = null;
let backendProcess = null;
const BACKEND_PORT = 5000;
const BACKEND_HOST = '127.0.0.1';

// IPC handler: Fast & resilient hardware parameters query via Backend API or Native Node
ipcMain.handle('get-system-parameters', async () => {
  // 1. Try authoritative backend route first (fast local HTTP)
  const tryBackend = () => {
    return new Promise((resolve) => {
      const http = require('http');
      const req = http.get('http://127.0.0.1:5000/api/license/parameters', { timeout: 1500 }, (res) => {
        if (res.statusCode === 200) {
          let body = '';
          res.on('data', chunk => { body += chunk; });
          res.on('end', () => {
            try {
              const parsed = JSON.parse(body);
              if (parsed && parsed.status === 'success' && parsed.data) {
                return resolve(parsed);
              }
            } catch (e) {}
            resolve(null);
          });
        } else {
          resolve(null);
        }
      });
      req.on('error', () => resolve(null));
      req.on('timeout', () => { req.destroy(); resolve(null); });
    });
  };

  const fromBackend = await tryBackend();
  if (fromBackend) return fromBackend;

  // 2. Native Node.js & Windows fallback
  return new Promise((resolve) => {
    try {
      const os = require('os');
      const crypto = require('crypto');
      const netInterfaces = os.networkInterfaces();
      let macAddress = '00:00:00:00:00:00';
      const allMacs = [];

      for (const name of Object.keys(netInterfaces)) {
        for (const iface of netInterfaces[name]) {
          if (iface.mac && iface.mac !== '00:00:00:00:00:00') {
            const formatted = iface.mac.toUpperCase();
            if (!allMacs.includes(formatted)) allMacs.push(formatted);
            if (macAddress === '00:00:00:00:00:00') {
              macAddress = formatted.replace(/[:-]/g, '');
            }
          }
        }
      }
      if (macAddress === '00:00:00:00:00:00' && allMacs.length > 0) {
        macAddress = allMacs[0];
      }

      const psScript = `
$u = (Get-CimInstance Win32_ComputerSystemProduct -ErrorAction SilentlyContinue).UUID
if (-not $u) { $u = (Get-ItemProperty -Path 'HKLM:\\SOFTWARE\\Microsoft\\Cryptography' -ErrorAction SilentlyContinue).MachineGuid }
$m = (Get-CimInstance Win32_BaseBoard -ErrorAction SilentlyContinue).SerialNumber
$b = (Get-CimInstance Win32_BIOS -ErrorAction SilentlyContinue).SerialNumber
$d = ((Get-CimInstance Win32_DiskDrive -ErrorAction SilentlyContinue).SerialNumber | Where-Object { $_ } | Sort-Object) -join ','
[PSCustomObject]@{ UUID = $u; MB = $m; BIOS = $b; DISK = $d } | ConvertTo-Json -Compress
`.trim();

      const rawMac = macAddress.replace(/[:-]/g, '').toUpperCase();
      const b64 = Buffer.from(psScript, 'utf16le').toString('base64');
      exec(`powershell -NoProfile -EncodedCommand ${b64}`, { timeout: 3500 }, (err, stdout) => {
        let uuid = 'UUID-' + rawMac;
        let mb = 'MB-' + rawMac;
        let bios = 'BIOS-' + rawMac;
        let disk = 'DISK_' + rawMac;

        if (!err && stdout) {
          try {
            const p = JSON.parse(stdout.trim());
            if (p.UUID) uuid = String(p.UUID).trim().toUpperCase();
            if (p.MB) mb = String(p.MB).trim();
            if (p.BIOS) bios = String(p.BIOS).trim();
            if (p.DISK) disk = String(p.DISK).trim();
          } catch (e) {}
        }

        const fp = crypto.createHash('sha256').update(`${rawMac}|${uuid.toUpperCase()}|${mb.toUpperCase()}|${bios.toUpperCase()}|${disk.toUpperCase()}`).digest('hex').toUpperCase();

        resolve({
          status: 'success',
          data: {
            MacAddress: macAddress,
            RawMac: rawMac,
            AllMacs: allMacs,
            SystemUuid: uuid,
            MotherboardSerial: mb,
            BiosSerial: bios,
            DiskSerial: disk,
            Sha256Checksum: fp,
            Fingerprint: fp
          }
        });
      });
    } catch (e) {
      resolve(null);
    }
  });
});

// IPC handler: Download & Save Machine Parameters File
ipcMain.handle('download-parameters', async (event, payload) => {
  try {
    const downloadsDir = app.getPath('downloads');
    const rawMac = (payload && payload.rawMac) || 'HOST';
    const fileName = `machine_parameters_${rawMac}.txt`;
    const targetFile = path.join(downloadsDir, fileName);

    const content = (payload && payload.content) || '';
    fs.writeFileSync(targetFile, content, 'utf8');

    // Automatically highlight the newly downloaded parameters file in Windows File Explorer
    try {
      shell.showItemInFolder(targetFile);
    } catch (e) {}

    return { success: true, filePath: targetFile, fileName };
  } catch (err) {
    console.error('Error saving parameters to downloads:', err);
    return { success: false, error: err.message };
  }
});

// IPC handler: Check CAD dependencies and system readiness
ipcMain.handle('check-cad-system', async () => {
  return new Promise((resolve) => {
    const isWin = process.platform === 'win32';
    const is64Bit = process.arch === 'x64';
    
    let vcInstalled = false;
    if (isWin) {
      const sys32 = path.join(process.env.SystemRoot || 'C:\\Windows', 'System32');
      const vc1 = path.join(sys32, 'vcruntime140.dll');
      const vc2 = path.join(sys32, 'vcruntime140_1.dll');
      const vc3 = path.join(sys32, 'msvcp140.dll');
      // All 3 runtime libraries required for 64-bit Python and OpenCASCADE / CadQuery C++ extensions
      if (fs.existsSync(vc1) && fs.existsSync(vc2) && fs.existsSync(vc3)) {
        vcInstalled = true;
      }
    }

    const http = require('http');
    const req = http.get('http://127.0.0.1:5000/api/system/cad-status', { timeout: 1500 }, (res) => {
      let body = '';
      res.on('data', chunk => { body += chunk; });
      res.on('end', () => {
        try {
          const parsed = JSON.parse(body);
          if (parsed && parsed.status === 'success') {
            return resolve(parsed);
          }
        } catch (e) {}
        resolve({
          status: 'success',
          system: { os: process.platform, architecture: process.arch, is_64bit: is64Bit },
          dependencies: {
            vc_redist_x64: { installed: vcInstalled, required: true },
            opencascade_cadquery: { ready: true, required: true },
            trimesh_engine: { ready: true, required: true }
          },
          all_required_ready: vcInstalled
        });
      });
    });

    req.on('error', () => {
      resolve({
        status: 'success',
        system: { os: process.platform, architecture: process.arch, is_64bit: is64Bit },
        dependencies: {
          vc_redist_x64: { installed: vcInstalled, required: true },
          opencascade_cadquery: { ready: true, required: true },
          trimesh_engine: { ready: true, required: true }
        },
        all_required_ready: vcInstalled
      });
    });
    req.setTimeout(1500, () => {
      req.destroy();
      resolve({
        status: 'success',
        system: { os: process.platform, architecture: process.arch, is_64bit: is64Bit },
        dependencies: {
          vc_redist_x64: { installed: vcInstalled, required: true },
          opencascade_cadquery: { ready: true, required: true },
          trimesh_engine: { ready: true, required: true }
        },
        all_required_ready: vcInstalled
      });
    });
  });
});

// IPC handler: Download & Install Microsoft Visual C++ 2015-2022 Redistributable with user consent
ipcMain.handle('install-vc-redist', async () => {
  return new Promise((resolve) => {
    try {
      const https = require('https');
      const tempPath = path.join(app.getPath('temp'), 'vc_redist.x64.exe');
      const file = fs.createWriteStream(tempPath);
      const url = 'https://aka.ms/vs/17/release/vc_redist.x64.exe';

      const downloadReq = (targetUrl) => {
        https.get(targetUrl, (response) => {
          if (response.statusCode >= 300 && response.statusCode < 400 && response.headers.location) {
            return downloadReq(response.headers.location);
          }
          if (response.statusCode !== 200) {
            return resolve({ success: false, error: `Download failed with HTTP ${response.statusCode}` });
          }

          response.pipe(file);
          file.on('finish', () => {
            file.close(() => {
              const cmd = `Start-Process -FilePath "${tempPath}" -ArgumentList "/install /passive /norestart" -Wait -Verb RunAs`;
              const b64 = Buffer.from(cmd, 'utf16le').toString('base64');
              exec(`powershell -NoProfile -EncodedCommand ${b64}`, (err) => {
                if (err) {
                  return resolve({ success: false, error: 'Installation cancelled or failed. Please run manually: ' + tempPath });
                }
                resolve({ success: true, message: 'Microsoft Visual C++ Redistributable installed successfully.' });
              });
            });
          });
        }).on('error', (err) => {
          fs.unlink(tempPath, () => {});
          resolve({ success: false, error: err.message });
        });
      };

      downloadReq(url);
    } catch (err) {
      resolve({ success: false, error: err.message });
    }
  });
});

// Request single instance lock
const gotTheLock = app.requestSingleInstanceLock();
if (!gotTheLock) {
  try {
    fs.appendFileSync(path.join(app.getPath('userData'), 'main.log'), `${new Date().toISOString()} - Exited: single instance lock already held\n`);
  } catch (e) {}
  app.quit();
  return;
} else {
  app.on('second-instance', () => {
    if (mainWindow) {
      if (mainWindow.isMinimized()) mainWindow.restore();
      mainWindow.show();
      mainWindow.focus();
    }
  });
}

// Kill backend processes quietly and synchronously
function killBackendProcesses() {
  if (process.platform === 'win32') {
    const { execSync } = require('child_process');
    try {
      execSync('taskkill /F /IM 3d-model-viewer-backend.exe /T', { stdio: 'ignore', timeout: 2000 });
    } catch (e) {}
    try {
      execSync('taskkill /F /IM 3d-model-viewer-backend-x86_64-pc-windows-msvc.exe /T', { stdio: 'ignore', timeout: 2000 });
    } catch (e) {}
    try {
      execSync('taskkill /F /IM 3d-model-viewer-backend-x86_64-pc-windows-gnu.exe /T', { stdio: 'ignore', timeout: 2000 });
    } catch (e) {}
  }
}

// Find backend binary or local python interpreter
function getBackendLaunchTarget() {
  const binaryPaths = [
    path.join(process.resourcesPath, 'bin', '3d-model-viewer-backend.exe'),
    path.join(process.resourcesPath, 'bin', '3d-model-viewer-backend-x86_64-pc-windows-msvc.exe'),
    path.join(process.resourcesPath, 'bin', '3d-model-viewer-backend-x86_64-pc-windows-gnu.exe'),
    path.join(__dirname, 'bin', '3d-model-viewer-backend.exe'),
    path.join(__dirname, 'bin', '3d-model-viewer-backend-x86_64-pc-windows-msvc.exe'),
    path.join(__dirname, 'bin', '3d-model-viewer-backend-x86_64-pc-windows-gnu.exe'),
    path.join(app.getAppPath(), 'bin', '3d-model-viewer-backend.exe')
  ];

  for (const p of binaryPaths) {
    if (fs.existsSync(p)) return { exe: p, args: [], cwd: path.dirname(p) };
  }

  // Local venv python fallback
  const pyCandidates = [
    path.join(__dirname, '..', 'backend', 'venv', 'Scripts', 'python.exe'),
    path.join(app.getAppPath(), '..', 'backend', 'venv', 'Scripts', 'python.exe')
  ];

  for (const py of pyCandidates) {
    if (fs.existsSync(py)) {
      const appPy = path.join(path.dirname(path.dirname(py)), 'app.py');
      if (fs.existsSync(appPy)) {
        return { exe: py, args: [appPy], cwd: path.dirname(appPy) };
      }
    }
  }

  return null;
}

// Ensure persistent application directories exist for user data & license storage
function ensureLicenseDeployed() {
  const targetDirs = [
    app.getPath('userData'),
    path.join(app.getPath('userData'), 'backend-data')
  ];

  for (const d of targetDirs) {
    try {
      if (!fs.existsSync(d)) fs.mkdirSync(d, { recursive: true });
    } catch (e) {}
  }
}

// Check if backend port is already open
function checkBackendActive(callback) {
  let done = false;
  const finish = (val) => {
    if (!done) {
      done = true;
      callback(val);
    }
  };
  const req = http.get(`http://${BACKEND_HOST}:${BACKEND_PORT}/api/license/status`, (res) => {
    finish(true);
  });
  req.on('error', () => {
    finish(false);
  });
  req.setTimeout(600, () => {
    req.destroy();
    finish(false);
  });
}

// Start Python Backend in Background
function startBackendService() {
  ensureLicenseDeployed();
  killBackendProcesses(); // Terminate any stale/zombie backend process holding port 5000

  setTimeout(() => {
    const target = getBackendLaunchTarget();
    if (!target) {
      console.warn('Backend binary not found. Assuming standalone web mode.');
      return;
    }

    const userDataDir = app.getPath('userData');
    const backendDataDir = path.join(userDataDir, 'backend-data');
    try {
      if (!fs.existsSync(backendDataDir)) fs.mkdirSync(backendDataDir, { recursive: true });
    } catch (e) {}

    const env = Object.assign({}, process.env, {
      PORT: String(BACKEND_PORT),
      HOST: BACKEND_HOST,
      PYTHONUNBUFFERED: '1',
      APPDATA: process.env.APPDATA || path.dirname(userDataDir),
      LOCALAPPDATA: process.env.LOCALAPPDATA || path.dirname(userDataDir)
    });

    console.log(`Spawning backend: ${target.exe} ${target.args.join(' ')}`);
    let outStream = 'ignore';
    let errStream = 'ignore';
    try {
      const logPath = path.join(userDataDir, 'backend.log');
      outStream = fs.openSync(logPath, 'a');
      errStream = fs.openSync(logPath, 'a');
    } catch (e) {}

    try {
      backendProcess = spawn(target.exe, target.args, {
        cwd: backendDataDir,
        env: env,
        windowsHide: true,
        stdio: ['ignore', outStream, errStream]
      });

      backendProcess.on('error', (err) => {
        console.error('Failed to spawn backend process:', err);
        try {
          fs.appendFileSync(path.join(userDataDir, 'backend.log'), `${new Date().toISOString()} - Spawn error: ${err.message}\n`);
        } catch (e) {}
      });

      backendProcess.on('exit', (code, signal) => {
        console.log(`Backend process exited with code ${code}, signal: ${signal}`);
        try {
          fs.appendFileSync(path.join(userDataDir, 'backend.log'), `${new Date().toISOString()} - Backend process exited with code ${code}, signal ${signal}\n`);
        } catch (e) {}

        // Check if backend exited abnormally due to missing Visual C++ Runtime on fresh PC
        if (code !== 0 && code !== null) {
          const sys32 = path.join(process.env.SystemRoot || 'C:\\Windows', 'System32');
          const vc1 = path.join(sys32, 'vcruntime140.dll');
          const vc2 = path.join(sys32, 'vcruntime140_1.dll');
          const vc3 = path.join(sys32, 'msvcp140.dll');
          const isVcMissing = !fs.existsSync(vc1) || !fs.existsSync(vc2) || !fs.existsSync(vc3);
          if (isVcMissing) {
            dialog.showMessageBox(mainWindow || null, {
              type: 'warning',
              title: '3D Model Viewer — Missing System Component',
              message: 'Microsoft Visual C++ 2015-2022 Redistributable (x64) is required for 3D model conversion engines.',
              detail: 'Please install the official Microsoft runtime package to enable STEP, IGES, and CAD processing.\n\nWould you like to open the official download page now?',
              buttons: ['Download Runtime', 'Continue'],
              defaultId: 0
            }).then(({ response }) => {
              if (response === 0) {
                shell.openExternal('https://aka.ms/vs/17/release/vc_redist.x64.exe');
              }
            });
          }
        }
      });
    } catch (spawnErr) {
      console.error('Exception spawning backend:', spawnErr);
    }
  }, 350);
}

function getWindowIcon() {
  const possiblePaths = [
    path.join(process.resourcesPath || '', 'icon.ico'),
    path.join(process.resourcesPath || '', 'icon.png'),
    path.join(__dirname, 'icon.ico'),
    path.join(__dirname, 'frontend', 'icon.png'),
    path.join(app.getAppPath(), 'icon.ico'),
    path.join(app.getAppPath(), 'frontend', 'icon.png'),
    path.join(__dirname, '..', 'frontend', 'public', 'icon.png')
  ];
  for (const p of possiblePaths) {
    try {
      if (fs.existsSync(p)) return p;
    } catch (e) {}
  }
  return undefined;
}

function createWindow() {
  const iconPath = getWindowIcon();
  mainWindow = new BrowserWindow({
    width: 1360,
    height: 900,
    minWidth: 1024,
    minHeight: 700,
    title: '3D Model Viewer',
    icon: iconPath,
    webPreferences: {
      preload: path.join(__dirname, 'preload.cjs'),
      nodeIntegration: false,
      contextIsolation: true,
      webSecurity: false
    },
    autoHideMenuBar: true,
    show: false
  });

  mainWindow.removeMenu();
  mainWindow.setMenuBarVisibility(false);

  // Prevent any second blank window or popups from opening
  mainWindow.webContents.setWindowOpenHandler(({ url }) => {
    if (url && (url.startsWith('http:') || url.startsWith('https:'))) {
      shell.openExternal(url);
    }
    return { action: 'deny' };
  });

  mainWindow.setTitle('3D Model Viewer');
  if (iconPath && typeof mainWindow.setIcon === 'function') {
    try { mainWindow.setIcon(iconPath); } catch (e) {}
  }

  // Prevent any web page from overriding the window title
  mainWindow.on('page-title-updated', (e) => {
    e.preventDefault();
    mainWindow.setTitle('3D Model Viewer');
  });

  const frontendPath = path.join(__dirname, 'frontend', 'index.html');
  if (fs.existsSync(frontendPath)) {
    mainWindow.loadFile(frontendPath);
  } else {
    mainWindow.loadURL(`http://${BACKEND_HOST}:${BACKEND_PORT}`);
  }

  // Safety fallback: if ready-to-show hasn't fired within 2.5s, force window to appear
  const showSafetyTimeout = setTimeout(() => {
    if (mainWindow && !mainWindow.isDestroyed() && !mainWindow.isVisible()) {
      console.log('Safety timeout: forcing mainWindow.show() to ensure UI appears');
      mainWindow.setTitle('3D Model Viewer');
      if (iconPath && typeof mainWindow.setIcon === 'function') {
        try { mainWindow.setIcon(iconPath); } catch (e) {}
      }
      mainWindow.show();
      mainWindow.focus();
    }
  }, 2500);

  mainWindow.once('ready-to-show', () => {
    clearTimeout(showSafetyTimeout);
    mainWindow.setTitle('3D Model Viewer');
    if (iconPath && typeof mainWindow.setIcon === 'function') {
      try { mainWindow.setIcon(iconPath); } catch (e) {}
    }
    mainWindow.show();
    mainWindow.focus();
  });

  mainWindow.webContents.on('did-fail-load', (event, errorCode, errorDescription, validatedURL) => {
    clearTimeout(showSafetyTimeout);
    console.error(`Page failed to load: ${errorCode} - ${errorDescription} (${validatedURL})`);
    if (mainWindow && !mainWindow.isDestroyed()) {
      mainWindow.show();
      dialog.showErrorBox(
        '3D Model Viewer - Interface Load Error',
        `Failed to load application frontend:\n${errorDescription} (Error ${errorCode})\n\nTarget URL: ${validatedURL}\n\nPlease check installation integrity.`
      );
    }
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

app.whenReady().then(() => {
  killBackendProcesses();
  startBackendService();
  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('will-quit', () => {
  killBackendProcesses();
  if (backendProcess) {
    try {
      backendProcess.kill();
    } catch (e) {}
  }
});
