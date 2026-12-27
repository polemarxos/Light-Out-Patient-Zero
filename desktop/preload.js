// the only door between the page and the program: the button of the update
const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('LO', { go: () => ipcRenderer.send('update-go') });
