// Zaman Games Converter - renderer.
const $ = (s) => document.querySelector(s);
let snap = null;

const STATUS = { queued: 'مستني', running: 'بيحوّل', done: 'تم', cancelled: 'اتلغى', error: 'فشل' };
const KIND = { createcd: 'سي دي', createdvd: 'دي في دي' };
const ERR = {
  no_chdman: 'أداة التحويل مش موجودة', no_input: 'الملف مش موجود', bad_type: 'نوع الملف مش مدعوم',
  chdman_failed: 'التحويل فشل', cancelled: 'اتلغى', empty_output: 'الملف الناتج فاضي', busy: 'التحويل شغال',
  no_outdir: 'فولدر الحفظ مش متاح',
};
const COVER = { found: 'الغلاف اتوجد', missing: 'مفيش غلاف مطابق', skipped: 'اختار نظام عشان الغلاف' };

function show(id) {
  document.querySelectorAll('.screen').forEach((s) => s.classList.add('hidden'));
  $('#scr-' + id).classList.remove('hidden');
  document.querySelectorAll('.navbtn').forEach((b) => b.classList.toggle('on', b.dataset.screen === id));
}

function renderTool() {
  const has = !!(snap && snap.chdman);
  $('#toolBanner').classList.toggle('hidden', has);
  $('#setToolInfo').textContent = has
    ? 'متثبتة وجاهزة' + (snap.pin ? ' - إصدار ' + snap.pin.version : '')
    : 'مش متثبتة. نزّلها مرة واحدة وهتفضل جاهزة.';
}

function renderQueue() {
  const items = (snap && snap.items) || [];
  $('#qEmpty').classList.toggle('hidden', items.length > 0);
  $('#qCount').textContent = items.length ? items.length + ' ملف' : '';
  const pill = $('#navQueuePill');
  const active = items.filter((i) => i.status === 'queued' || i.status === 'running').length;
  pill.classList.toggle('hidden', !active);
  pill.textContent = active || '';
  const list = $('#qList');
  list.innerHTML = '';
  for (const it of items) {
    const row = document.createElement('div'); row.className = 'q-item';
    const name = document.createElement('span'); name.className = 'name'; name.textContent = it.label || it.input; name.title = it.input;
    const badge = document.createElement('span'); badge.className = 'badge'; badge.textContent = KIND[it.mode] || it.mode;
    row.append(name, badge);
    if (it.cover) {
      const cb = document.createElement('span');
      cb.className = 'cover-badge' + (it.cover === 'found' ? ' found' : '');
      cb.textContent = COVER[it.cover] || it.cover;
      row.appendChild(cb);
    }
    const mid = document.createElement('div'); mid.className = 'q-mid';
    const bar = document.createElement('div'); bar.className = 'bar';
    const fill = document.createElement('i'); fill.style.width = (it.pct || 0) + '%';
    if (it.status === 'done') fill.style.background = 'var(--ok)';
    if (it.status === 'error') fill.style.background = 'var(--err)';
    bar.appendChild(fill); mid.appendChild(bar);
    const st = document.createElement('span');
    st.className = 'q-status' + (it.status === 'done' ? ' done' : it.status === 'error' ? ' error' : '');
    let txt = STATUS[it.status] || it.status;
    if (it.status === 'running') txt += ' ' + Math.floor(it.pct || 0) + '%';
    if (it.status === 'error') txt = (ERR[it.error] || ERR.chdman_failed) + (it.reason ? ': ' + it.reason : '');
    st.textContent = txt; mid.appendChild(st);
    row.appendChild(mid);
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
  renderBottom();
}

function renderBottom() {
  const items = (snap && snap.items) || [];
  const queued = items.filter((i) => i.status === 'queued').length;
  const running = snap && snap.running;
  const has = !!(snap && snap.chdman);
  const btn = $('#btnStart');
  btn.disabled = !queued || running || !has;
  btn.textContent = running ? 'بيحوّل...' : 'حوّل الألعاب';
  if (running) { $('#bstatTitle').textContent = 'التحويل شغال'; $('#bstatSub').textContent = 'تابع التقدّم من شاشة الطابور.'; }
  else if (!has) { $('#bstatTitle').textContent = 'أداة التحويل مش متثبتة'; $('#bstatSub').textContent = 'نزّل chdman من البانر فوق الأول.'; }
  else if (!queued) { $('#bstatTitle').textContent = 'جاهز للتحويل'; $('#bstatSub').textContent = 'اختار النظام وضيف ملفاتك، والباقي علينا.'; }
  else { $('#bstatTitle').textContent = 'جاهز للتحويل'; $('#bstatSub').textContent = queued + (queued === 1 ? ' ملف في الطابور.' : ' ملفات في الطابور.'); }
}

function renderPrefs() {
  const p = (snap && snap.prefs) || { system: 'auto', boxart: false, outDir: null };
  $('#selSystem').value = p.system;
  $('#chkBoxart').checked = !!p.boxart;
  $('#setBoxart').checked = !!p.boxart;
  $('#outPath').textContent = p.outDir || 'جنب الملف الأصلي';
  $('#outPath').style.direction = p.outDir ? 'ltr' : 'rtl';
  $('#btnOutReset').classList.toggle('hidden', !p.outDir);
  $('#setBeside').classList.toggle('on', !p.outDir);
  $('#setDir').classList.toggle('on', !!p.outDir);
}

async function refresh() {
  snap = await window.zgc.state();
  $('#aboutVer').textContent = 'الإصدار ' + snap.version;
  renderQueue(); renderPrefs(); renderTool();
}

async function addPaths(paths) {
  if (!paths || !paths.length) return;
  const r = await window.zgc.enqueue(paths);
  if (r && (r.added || r.skipped || r.failed)) {
    if (r.failed) { $('#bstatTitle').textContent = 'في أرشيف مااتفتحش'; $('#bstatSub').textContent = 'اتأكد إن الملف سليم ومن نوع مدعوم.'; }
    if (r.added) show('queue');
  }
}

window.addEventListener('DOMContentLoaded', async () => {
  await refresh();
  window.zgc.onEvent((p) => {
    if (p.type === 'queue') { snap = p.snap; renderQueue(); renderPrefs(); renderTool(); }
    if (p.type === 'tool') {
      $('#dlProg').classList.remove('hidden');
      $('#dlFill').style.width = p.pct + '%';
      $('#dlPct').textContent = p.pct + '%';
    }
    if (p.type === 'verify') {
      $('#verifyBox').classList.remove('hidden');
      if (p.state === 'running') { $('#verifyFill').style.width = (p.pct || 0) + '%'; $('#verifyStatus').textContent = 'بيفحص... ' + Math.floor(p.pct || 0) + '%'; }
      if (p.state === 'ok') { $('#verifyFill').style.width = '100%'; $('#verifyFill').style.background = 'var(--ok)'; $('#verifyStatus').textContent = 'الملف سليم.'; }
      if (p.state === 'error') { $('#verifyFill').style.background = 'var(--err)'; $('#verifyStatus').textContent = 'فيه مشكلة: ' + (p.reason || ''); }
    }
  });

  document.querySelectorAll('.navbtn').forEach((b) => { b.onclick = () => show(b.dataset.screen); });

  $('#btnFiles').onclick = async () => addPaths(await window.zgc.pickFiles());
  $('#btnStart').onclick = async () => { const r = await window.zgc.start(); if (r && r.ok) show('queue'); };
  $('#btnClear').onclick = async () => { await window.zgc.clearDone(); };
  $('#btnInstall').onclick = async (e) => {
    e.target.disabled = true; e.target.textContent = 'بينزّل...';
    const r = await window.zgc.installTool();
    e.target.disabled = false; e.target.textContent = 'نزّل الأداة';
    if (!r.ok) { $('#dlPct').textContent = 'فشل التنزيل: ' + r.error; $('#dlProg').classList.remove('hidden'); }
    else $('#dlProg').classList.add('hidden');
    await refresh();
  };
  $('#btnReinstall').onclick = () => { show('convert'); $('#btnInstall').click(); };
  $('#btnToolDir').onclick = () => window.zgc.openToolDir();
  $('#btnOutDir').onclick = async () => {
    const d = await window.zgc.pickOutDir();
    if (d) { snap = await window.zgc.setOutDir(d); renderPrefs(); renderQueue(); }
  };
  $('#btnOutReset').onclick = async () => { snap = await window.zgc.setOutDir(null); renderPrefs(); renderQueue(); };
  $('#setBeside').onclick = async () => { snap = await window.zgc.setOutDir(null); renderPrefs(); };
  $('#setDir').onclick = async () => {
    const d = await window.zgc.pickOutDir();
    if (d) { snap = await window.zgc.setOutDir(d); renderPrefs(); }
  };
  $('#selSystem').onchange = async (e) => { snap = await window.zgc.setPref({ system: e.target.value }); };
  $('#chkBoxart').onchange = async (e) => { snap = await window.zgc.setPref({ boxart: e.target.checked }); renderPrefs(); };
  $('#setBoxart').onchange = async (e) => { snap = await window.zgc.setPref({ boxart: e.target.checked }); renderPrefs(); };
  $('#btnVerify').onclick = async () => {
    const f = await window.zgc.pickChd();
    if (f) { $('#verifyFill').style.background = 'var(--accent)'; $('#verifyFill').style.width = '0'; await window.zgc.verify(f); }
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
