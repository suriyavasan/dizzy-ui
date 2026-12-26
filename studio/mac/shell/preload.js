// Only the page before the studio may talk to the app. The studio itself gets nothing.
const { contextBridge, ipcRenderer } = require('electron')
if (location.protocol === 'file:') contextBridge.exposeInMainWorld('app', {
  say: m => ipcRenderer.send('app', String(m)),
  show: f => ipcRenderer.on('show', (_, ...a) => f(...a)),
  progress: f => ipcRenderer.on('progress', (_, d) => f(d)),
})
