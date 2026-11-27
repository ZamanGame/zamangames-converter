// Zaman Games Converter - renderer.
const $ = (s) => document.querySelector(s);
let snap = null;

const STATUS = {
  queued: 'مستني',
  running: 'بيحوّل',
  done: 'تم',
  cancelled: 'اتلغى',
  error: 'فشل',
};
const KIND = { createcd: 'سي دي', createdvd: 'دي في دي' };
const ERR = {
  no_chdman: 'أداة التحويل مش موجودة',
  no_input: 'الملف مش موجود',
  bad_type: 'نوع الملف مش مدعوم',
  chdman_failed: 'التحويل فشل',
  cancelled: 'اتلغى',
  empty_output: 'الملف الناتج فاضي',
  busy: 'التحويل شغال',
};

function renderTool() {
  const banner = $('#toolBanner');
  const box = $('#toolState');
  if (snap && snap.chdman) {
    banner.classList.add('hidden');
    box.textContent = 'chdman جاهز' + (snap.pin ? ' · v' + snap.pin.version : '');
  } else {
    banner.classList.remove('hidden');
    box.textContent = '';
  }
}

function renderQueue() {
  const list = $('#qList');
  const items = (snap && snap.items) || [];
  $('#qEmpty').classList.toggle('hidden', items.length > 0);
  $('#qCount').textContent = items.length ? items.length + ' ملف' : '';
  $('#btnStart').disabled = !items.some((i) => i.status === 'queued') || (snap && snap.running) || !(snap && snap.chdman);
  list.innerHTML = '';
  for (const it of items) {
    const row = document.createElement('div');
    row.className = 'q-item';
    const name = document.createElement('span'); name.className = 'name'; name.textContent = it.input; name.title = it.input;
    const badge = document.createElement('span'); badge.className = 'badge'; badge.textContent = KIND[it.mode] || it.mode;
    const mid = document.createElement('div'); mid.className = 'q-mid';
    const bar = document.createElement('div'); bar.className = 'bar';
    const fill = document.createElement('i'); fill.style.width = (it.pct || 0) + '%';
    if (it.status === 'done') fill.style.background = 'var(--ok)';
    if (it.status === 'error') fill.style.background = 'var(--err)';
    bar.appendChild(fill); mid.appendChild(bar);
    const st = document.createElement('span'); st.className = 'q-status' + (it.status === 'done' ? ' done' : it.status === 'error' ? ' error' : '');
    let txt = STATUS[it.status] || it.status;
    if (it.status === 'running') txt += ' ' + Math.floor(it.pct || 0) + '%';
    if (it.status === 'error') txt = (ERR[it.error] || ERR.chdman_failed) + (it.reason ? ': ' + it.reason : '');
    st.textContent = txt; mid.appendChild(st);
    row.append(name, badge, mid);
    if (it.status === 'queued' || it.status === 'running') {
      const x = document.createElement('button'); x.className = 'q-x'; x.textContent = 'إلغاء';
      x.onclick = () => window.zgc.cancel(it.id);
      row.appendChild(x);
    } else if (it.status === 'done') {
      const f = document.createElement('button'); f.className = 'btn ghost'; f.textContent = 'افتح الفولدر';
      f.onclick = () => window.zgc.showOut(it.id);
      row.appendChild(f);
    }
    list.appendChild(row);
  }
  const running = snap && snap.running;
  $('#btnStart').textContent = running ? 'بيحوّل...' : 'ابدأ التحويل';
  renderTool();
}

function renderOutDir() {
  const dir = snap && snap.outDir;
  $('#optBeside').classList.toggle('on', !dir);
  $('#optDir').classList.toggle('on', !!dir);
  $('#dirLabel').textContent = dir || '';
}

async function refresh() {
  snap = await window.zgc.state();
  renderQueue(); renderOutDir();
}

async function addPaths(paths) {
  if (!paths || !paths.length) return;
  await window.zgc.enqueue(paths);
}

window.addEventListener('DOMContentLoaded', async () => {
  await refresh();
  window.zgc.onEvent((p) => {
    if (p.type === 'queue') { snap = p.snap; renderQueue(); renderOutDir(); }
    if (p.type === 'tool') {
      $('#dlProg').classList.remove('hidden');
      $('#dlFill').style.width = p.pct + '%';
      $('#dlPct').textContent = p.pct + '%';
    }
  });

  $('#btnFiles').onclick = async () => addPaths(await window.zgc.pickFiles());
  $('#btnFolder').onclick = async () => { const d = await window.zgc.pickOutDir(); if (d) addPaths([d]); };
  $('#btnStart').onclick = async () => { const r = await window.zgc.start(); if (r && r.error === 'no_chdman') renderTool(); };
  $('#btnClear').onclick = async () => { await window.zgc.clearDone(); };
  $('#btnInstall').onclick = async (e) => {
    e.target.disabled = true; e.target.textContent = 'بينزّل...';
    const r = await window.zgc.installTool();
    e.target.disabled = false; e.target.textContent = 'نزّل الأداة';
    if (!r.ok) { $('#dlPct').textContent = 'فشل التنزيل: ' + r.error; $('#dlProg').classList.remove('hidden'); }
    else $('#dlProg').classList.add('hidden');
    await refresh();
  };
  $('#optBeside').onclick = async () => { snap = await window.zgc.setOutDir(null); renderOutDir(); renderQueue(); };
  $('#optDir').onclick = async () => {
    const d = await window.zgc.pickOutDir();
    if (d) { snap = await window.zgc.setOutDir(d); renderOutDir(); renderQueue(); }
  };

  const drop = $('#drop');
  drop.addEventListener('dragover', (e) => { e.preventDefault(); drop.classList.add('over'); });
  drop.addEventListener('dragleave', () => drop.classList.remove('over'));
  drop.addEventListener('drop', async (e) => {
    e.preventDefault(); drop.classList.remove('over');
    const paths = [];
    for (const f of e.dataTransfer.files) { try { const p = window.zgc.pathForFile(f); if (p) paths.push(p); } catch { /* skip */ } }
    addPaths(paths);
  });
});
