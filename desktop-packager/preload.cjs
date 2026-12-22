const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  platform: process.platform,
  isDesktop: true,
  appVersion: '1.0.0',
  getMachineParameters: () => ipcRenderer.invoke('get-system-parameters'),
  saveParametersFile: (payload) => ipcRenderer.invoke('download-parameters', payload),
  checkCadSystem: () => ipcRenderer.invoke('check-cad-system'),
  installVcRedist: () => ipcRenderer.invoke('install-vc-redist')
});
