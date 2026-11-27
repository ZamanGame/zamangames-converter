# Sequential conversion queue: one chdman run at a time, per-item cancel.
import os
import threading
from . import converter


class Queue:
    def __init__(self):
        self.items = []
        self.out_dir = None
        self.running = False
        self.on_change = None
        self.on_item_done = None
        self._next_id = 1
        self._current_cancel = None

    def _emit(self):
        if self.on_change:
            try:
                self.on_change()
            except Exception:
                pass

    # entries: paths, or dicts {input, label?, out_base?} for files extracted from an archive.
    def add(self, entries):
        added = skipped = 0
        for e in entries or []:
            p = e if isinstance(e, str) else (e or {}).get('input')
            mode = converter.detect_mode(p)
            if not mode or not os.path.exists(p or ''):
                skipped += 1
                continue
            dup = any(i['input'] == p and i['status'] in ('queued', 'running') for i in self.items)
            if dup:
                skipped += 1
                continue
            self.items.append({
                'id': self._next_id, 'input': p, 'mode': mode, 'status': 'queued', 'pct': 0.0,
                'out': None, 'error': None, 'reason': None, 'cover': None,
                'label': (isinstance(e, dict) and e.get('label')) or os.path.basename(p),
                'out_base': (isinstance(e, dict) and e.get('out_base')) or None,
            })
            self._next_id += 1
            added += 1
        self._emit()
        return {'added': added, 'skipped': skipped}

    def cancel(self, item_id):
        for it in self.items:
            if it['id'] == item_id:
                if it['status'] == 'queued':
                    it['status'] = 'cancelled'
                    self._emit()
                    return True
                if it['status'] == 'running' and self._current_cancel is not None:
                    self._current_cancel.set()
                    return True
        return False

    def clear_finished(self):
        n = len(self.items)
        self.items = [i for i in self.items if i['status'] in ('queued', 'running')]
        self._emit()
        return n - len(self.items)

    def set_out_dir(self, d):
        self.out_dir = d or None
        self._emit()

    def start(self, chdman):
        if self.running:
            return {'ok': False, 'error': 'busy'}
        if isinstance(chdman, str) and not os.path.exists(chdman or ''):
            return {'ok': False, 'error': 'no_chdman'}
        if self.out_dir:
            try:
                os.makedirs(self.out_dir, exist_ok=True)
            except OSError:
                return {'ok': False, 'error': 'no_outdir'}
        self.running = True
        self._emit()
        for it in self.items:
            if it['status'] != 'queued':
                continue
            cancel = threading.Event()
            self._current_cancel = cancel
            it['status'] = 'running'
            it['pct'] = 0.0
            it['out'] = converter.out_path_for(it['input'], self.out_dir or it['out_base'])
            self._emit()
            r = converter.convert(chdman, it['input'], mode=it['mode'], out=it['out'],
                                  cancel=cancel,
                                  on_progress=lambda p, i=it: (i.__setitem__('pct', p), self._emit()))
            if r['ok']:
                it['status'] = 'done'
                it['pct'] = 100.0
            elif r['error'] == 'cancelled':
                it['status'] = 'cancelled'
                it['pct'] = 0.0
            else:
                it['status'] = 'error'
                it['error'] = r['error']
                it['reason'] = r.get('reason')
            self._emit()
            if r['ok'] and self.on_item_done:
                try:
                    self.on_item_done(it)
                except Exception:
                    pass
                self._emit()
        self._current_cancel = None
        self.running = False
        self._emit()
        return {'ok': True}
