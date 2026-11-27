const { contextBridge, ipcRenderer, webUtils } = require('electron');
contextBridge.exposeInMainWorld('zgc', {
  state: () => ipcRenderer.invoke('zgc:state'),
  pickFiles: () => ipcRenderer.invoke('zgc:pick-files'),
  pickOutDir: () => ipcRenderer.invoke('zgc:pick-outdir'),
  setOutDir: (d) => ipcRenderer.invoke('zgc:set-outdir', d),
  enqueue: (paths) => ipcRenderer.invoke('zgc:enqueue', paths),
  start: () => ipcRenderer.invoke('zgc:start'),
  cancel: (id) => ipcRenderer.invoke('zgc:cancel', id),
  clearDone: () => ipcRenderer.invoke('zgc:clear'),
  showOut: (id) => ipcRenderer.invoke('zgc:show-out', id),
  installTool: () => ipcRenderer.invoke('zgc:install-tool'),
  pathForFile: (f) => webUtils.getPathForFile(f),
  onEvent: (cb) => {
    const h = (e, p) => cb(p);
    ipcRenderer.on('zgc:event', h);
    return () => ipcRenderer.removeListener('zgc:event', h);
  },
});
