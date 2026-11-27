// Zaman Games Converter - main process.
const { app, BrowserWindow, ipcMain, dialog, shell } = require('electron');
const fs = require('fs');
const path = require('path');
const conv = require('./main/converter');
const installer = require('./main/installer');
const archives = require('./main/archives');
const boxart = require('./main/boxart');
const tools = require('./main/tools');

const APP_NAME = 'Zaman Games Converter';
let win = null;
const queue = new conv.Queue();

const cfgFile = () => path.join(app.getPath('userData'), 'settings.json');
function cfgRead() { try { return JSON.parse(fs.readFileSync(cfgFile(), 'utf8')); } catch { return {}; } }
function cfgWrite(o) { try { fs.writeFileSync(cfgFile(), JSON.stringify(o)); } catch { /* unwritable */ } }

const toolDir = () => path.join(app.getPath('userData'), 'tools');
const extractDir = () => path.join(app.getPath('userData'), 'extracted');
function chdmanPath() { return installer.findExe(toolDir(), /^chdman\.exe$/i); }

function send(payload) { if (win && !win.isDestroyed()) win.webContents.send('zgc:event', payload); }
queue.onChange = () => send({ type: 'queue', snap: state() });

// After a successful conversion: optional box-art lookup (user-enabled, chosen system only).
queue.onItemDone = async (it) => {
  const cfg = cfgRead();
  if (!cfg.boxart) return;
  if (!cfg.system || cfg.system === 'auto') { it.cover = 'skipped'; return; }
  const base = path.basename(it.out, path.extname(it.out));
  const dest = path.join(path.dirname(it.out), base + '.png');
  const r = await boxart.fetch(cfg.system, base, dest);
  it.cover = r.ok ? 'found' : 'missing';
};

function state() {
  const snap = queue.snapshot();
  const cfg = cfgRead();
  return {
    ...snap,
    chdman: chdmanPath(),
    pin: installer.PIN ? { name: installer.PIN.name, version: installer.PIN.version } : null,
    prefs: { system: cfg.system || 'auto', boxart: !!cfg.boxart, outDir: cfg.outDir || null },
    version: app.getVersion(),
  };
}

// Expand dropped/picked entries: directories walk recursively, archives extract first.
function expand(paths) {
  const out = [];
  for (const p of paths || []) {
    let st; try { st = fs.statSync(p); } catch { continue; }
    if (st.isDirectory()) {
      let ents = [];
      try { ents = fs.readdirSync(p, { recursive: true, withFileTypes: true }); } catch { continue; }
      for (const e of ents) { if (e.isFile()) { const full = path.join(e.parentPath || e.path || p, e.name); if (conv.accept(full)) out.push(full); } }
    } else if (archives.isArchive(p)) {
      const dest = path.join(extractDir(), path.basename(p, path.extname(p)) + '-' + Date.now());
      const r = archives.extract(p, dest);
      if (!r.ok) { out.push({ input: p, _failed: r.error }); continue; }
      for (const f of r.files) out.push({ input: f, label: path.basename(p, path.extname(p)), outBase: path.dirname(p) });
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
      width: 1200, height: 800, minWidth: 980, minHeight: 640,
      title: APP_NAME,
      autoHideMenuBar: true,
      backgroundColor: '#0a1830',
      icon: path.join(__dirname, 'build', 'icon.png'),
      webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, nodeIntegration: false, sandbox: false },
    });
    win.loadFile(path.join(__dirname, 'src', 'index.html'));
    if (process.env.GH_TEST_HOOK) {
      try { require(process.env.GH_TEST_HOOK)(win); } catch (e) { console.error('hook', e); }
    }

    ipcMain.handle('zgc:state', () => state());
    ipcMain.handle('zgc:pick-files', async () => {
      const r = await dialog.showOpenDialog(win, {
        title: 'اختار ملفات الألعاب',
        properties: ['openFile', 'multiSelections'],
        filters: [{ name: 'Game files', extensions: ['cue', 'gdi', 'toc', 'bin', 'iso', 'zip', '7z', 'rar'] }],
      });
      return r.canceled ? [] : r.filePaths;
    });
    ipcMain.handle('zgc:pick-outdir', async () => {
      const r = await dialog.showOpenDialog(win, { title: 'اختار فولدر الحفظ', properties: ['openDirectory', 'createDirectory'] });
      return r.canceled ? null : r.filePaths[0];
    });
    ipcMain.handle('zgc:set-outdir', (e, dir) => { queue.setOutDir(dir || null); cfgWrite({ ...cfgRead(), outDir: dir || null }); return state(); });
    ipcMain.handle('zgc:set-pref', (e, o) => {
      const cfg = cfgRead();
      if (o && typeof o.system === 'string') cfg.system = o.system;
      if (o && typeof o.boxart === 'boolean') cfg.boxart = o.boxart;
      cfgWrite(cfg);
      send({ type: 'queue', snap: state() });
      return state();
    });
    ipcMain.handle('zgc:enqueue', (e, paths) => {
      const entries = expand(paths);
      const failed = entries.filter((x) => x && x._failed);
      const r = queue.add(entries.filter((x) => !(x && x._failed)));
      return { ...r, failed: failed.length };
    });
    ipcMain.handle('zgc:start', () => queue.start(chdmanPath()));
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
    ipcMain.handle('zgc:open-tooldir', () => { fs.mkdirSync(toolDir(), { recursive: true }); shell.openPath(toolDir()); });
    ipcMain.handle('zgc:pick-chd', async () => {
      const r = await dialog.showOpenDialog(win, {
        title: 'اختار ملف CHD',
        properties: ['openFile'],
        filters: [{ name: 'CHD', extensions: ['chd'] }],
      });
      return r.canceled ? null : r.filePaths[0];
    });
    ipcMain.handle('zgc:verify', async (e, file) => {
      send({ type: 'verify', state: 'running', pct: 0 });
      const r = await tools.verify({ chdman: chdmanPath(), input: file, onPct: (p) => send({ type: 'verify', state: 'running', pct: p }) });
      send({ type: 'verify', state: r.ok ? 'ok' : 'error', reason: r.reason || r.error });
      return r;
    });
  });
  app.on('window-all-closed', () => app.quit());
}
