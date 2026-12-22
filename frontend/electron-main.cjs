const { app, BrowserWindow } = require('electron');
const path = require('path');
const fs = require('fs');

if (app && typeof app.setName === 'function') {
  app.setName('3D Model Viewer');
}

let mainWindow = null;

function createWindow() {
  const iconPath = path.join(__dirname, 'public', 'icon.png');
  mainWindow = new BrowserWindow({
    width: 1360,
    height: 900,
    minWidth: 1024,
    minHeight: 700,
    title: '3D Model Viewer',
    icon: fs.existsSync(iconPath) ? iconPath : undefined,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      webSecurity: false
    },
    autoHideMenuBar: true,
    show: false
  });

  mainWindow.setTitle('3D Model Viewer');
  mainWindow.on('page-title-updated', (e) => {
    e.preventDefault();
    mainWindow.setTitle('3D Model Viewer');
  });

  const distHtml = path.join(__dirname, 'dist', 'index.html');
  if (fs.existsSync(distHtml)) {
    mainWindow.loadFile(distHtml);
  } else {
    mainWindow.loadURL('http://127.0.0.1:5173');
  }

  mainWindow.once('ready-to-show', () => {
    mainWindow.setTitle('3D Model Viewer');
    if (fs.existsSync(iconPath) && typeof mainWindow.setIcon === 'function') {
      try { mainWindow.setIcon(iconPath); } catch (e) {}
    }
    mainWindow.show();
    mainWindow.focus();
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

app.whenReady().then(() => {
  createWindow();
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});

