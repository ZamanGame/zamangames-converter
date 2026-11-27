// Zaman Games Converter - main process.
const { app, BrowserWindow, ipcMain, dialog, shell } = require('electron');
const fs = require('fs');
const path = require('path');
const conv = require('./main/converter');
const installer = require('./main/installer');

const APP_NAME = 'Zaman Games Converter';
let win = null;
const queue = new conv.Queue();

const cfgFile = () => path.join(app.getPath('userData'), 'settings.json');
function cfgRead() { try { return JSON.parse(fs.readFileSync(cfgFile(), 'utf8')); } catch { return {}; } }
function cfgWrite(o) { try { fs.writeFileSync(cfgFile(), JSON.stringify(o)); } catch { /* unwritable */ } }

const toolDir = () => path.join(app.getPath('userData'), 'tools');
function chdmanPath() {
  const found = installer.findExe(toolDir(), /^chdman\.exe$/i);
  return found;
}

function send(payload) { if (win && !win.isDestroyed()) win.webContents.send('zgc:event', payload); }
queue.onChange = (snap) => send({ type: 'queue', snap: state() });

function state() {
  const snap = queue.snapshot();
  return { ...snap, chdman: chdmanPath(), pin: installer.PIN ? { name: installer.PIN.name, version: installer.PIN.version } : null };
}

// Expand dropped/picked directories recursively into the disc images they contain.
function expand(paths) {
  const out = [];
  for (const p of paths || []) {
    let st; try { st = fs.statSync(p); } catch { continue; }
    if (st.isDirectory()) {
      let ents = [];
      try { ents = fs.readdirSync(p, { recursive: true, withFileTypes: true }); } catch { continue; }
      for (const e of ents) { if (e.isFile()) { const full = path.join(e.parentPath || e.path || p, e.name); if (conv.accept(full)) out.push(full); } }
    } else out.push(p);
  }
  return out;
}

const gotLock = app.requestSingleInstanceLock();
if (!gotLock) app.quit();
else {
  app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });
  app.whenReady().then(() => {
    queue.setOutDir(cfgRead().outDir || null);
    win = new BrowserWindow({
      width: 1120, height: 760, minWidth: 900, minHeight: 600,
      title: APP_NAME,
      autoHideMenuBar: true,
      backgroundColor: '#0a1830',
      icon: path.join(__dirname, 'build', 'icon.png'),
      webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, nodeIntegration: false, sandbox: false },
    });
    win.loadFile(path.join(__dirname, 'src', 'index.html'));
    // Dev/test hook: GH_TEST_HOOK points at a module that receives the window once loaded.
    if (process.env.GH_TEST_HOOK) {
      try { require(process.env.GH_TEST_HOOK)(win); } catch (e) { console.error('hook', e); }
    }

    ipcMain.handle('zgc:state', () => state());
    ipcMain.handle('zgc:pick-files', async () => {
      const r = await dialog.showOpenDialog(win, {
        title: 'اختار ملفات الأقراص',
        properties: ['openFile', 'multiSelections'],
        filters: [{ name: 'Disc images', extensions: ['cue', 'gdi', 'toc', 'bin', 'iso'] }],
      });
      return r.canceled ? [] : r.filePaths;
    });
    ipcMain.handle('zgc:pick-outdir', async () => {
      const r = await dialog.showOpenDialog(win, { title: 'اختار فولدر الحفظ', properties: ['openDirectory', 'createDirectory'] });
      return r.canceled ? null : r.filePaths[0];
    });
    ipcMain.handle('zgc:set-outdir', (e, dir) => { queue.setOutDir(dir || null); cfgWrite({ ...cfgRead(), outDir: dir || null }); return state(); });
    ipcMain.handle('zgc:enqueue', (e, paths) => queue.add(expand(paths)));
    ipcMain.handle('zgc:start', async () => {
      const r = await queue.start(chdmanPath());
      return r;
    });
    ipcMain.handle('zgc:cancel', (e, id) => queue.cancel(Number(id)));
    ipcMain.handle('zgc:clear', () => { queue.clearFinished(); return state(); });
    ipcMain.handle('zgc:show-out', (e, id) => {
      const it = queue.items.find((i) => i.id === Number(id));
      if (it && it.out && fs.existsSync(it.out)) shell.showItemInFolder(it.out);
    });
    ipcMain.handle('zgc:install-tool', async () => {
      const r = await installer.install(toolDir(), (pct) => send({ type: 'tool', pct }), null);
      send({ type: 'queue', snap: state() });
      return r;
    });
  });
  app.on('window-all-closed', () => app.quit());
}
