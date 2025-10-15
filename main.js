const { app, BrowserWindow } = require('electron');
const { exec } = require('child_process');
const path = require('path');

let flaskProcess = null;

function createWindow() {
  const win = new BrowserWindow({
    width: 1200,
    height: 800,
    webPreferences: {
      nodeIntegration: true,
      contextIsolation: false,
    }
  });

  // Load your web app's index.html file
  win.loadURL('http://127.0.0.1:5000');
}

app.whenReady().then(() => {
  // Start the Flask backend process
   flaskProcess = exec('backend\\venv\\Scripts\\python.exe backend/app.py', { cwd: __dirname });
  
  flaskProcess.stdout.on('data', (data) => {
    console.log(`Flask: ${data}`);
  });
  flaskProcess.stderr.on('data', (data) => {
    console.error(`Flask Error: ${data}`);
  });
  
  createWindow();
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('before-quit', () => {
  if (flaskProcess) {
    flaskProcess.kill();
  }
});

app.on('activate', () => {
  if (BrowserWindow.getAllWindows().length === 0) {
    createWindow();
  }
});