(() => {
  const key = 'school-textbook:handouts-true-false-view:v2';
  const worksheet = /^\/materials\/true-false\/hold-out-on-handouts\/set-[12]\.html(?:#answers)?$/;
  const page = location.pathname.match(/^(\/materials\/true-false\/hold-out-on-handouts\/set-[12])(?:-print-(questions|answers))?\.html$/);
  const stores = () => {
    const available = [];
    for (const name of ['sessionStorage', 'localStorage']) {
      try { available.push(window[name]); } catch {}
    }
    return available;
  };
  const valid = view => view && (view.path === null || (typeof view.path === 'string' && worksheet.test(view.path))) && Number.isSafeInteger(view.updatedAt);
  const writeLocal = view => {
    for (const storage of stores()) {
      try { storage.setItem(key, JSON.stringify(view)); } catch {}
    }
  };
  const readLocal = () => {
    for (const storage of stores()) {
      try {
        const view = JSON.parse(storage.getItem(key));
        if (valid(view)) return view;
      } catch {}
    }
    return null;
  };
  let lastPath, lastSave = 0;
  const save = path => {
    if (lastPath === path) return;
    lastPath = path;
    const view = {path, updatedAt: Math.max(Date.now(), lastSave + 1)};
    lastSave = view.updatedAt;
    writeLocal(view);
    // An embedded Site can be recreated with empty browser storage on refresh.
    // Save under the signed-in user's Site identity as well.
    fetch('/api/worksheet-view', {
      method: 'PUT', credentials: 'same-origin', keepalive: true,
      headers: {'Content-Type': 'application/json'}, body: JSON.stringify(view)
    }).catch(() => {});
  };

  if (!page) {
    if (location.pathname !== '/') return;
    const query = new URLSearchParams(location.search);
    const explicitList = ['grade', 'unit', 'lesson'].some(name => query.has(name));
    const navigation = performance.getEntriesByType('navigation')[0];
    if (explicitList || navigation?.type === 'back_forward') {
      save(null);
    } else {
      let interacted = false;
      const stopRestore = () => { interacted = true; save(null); };
      document.addEventListener('pointerdown', stopRestore, {once:true});
      document.addEventListener('keydown', stopRestore, {once:true});
      const restore = view => {
        if (interacted || !valid(view)) return;
        writeLocal(view);
        if (view.path) location.replace(view.path);
      };
      const local = readLocal();
      if (local) restore(local);
      else fetch('/api/worksheet-view', {credentials:'same-origin', cache:'no-store'})
        .then(response => response.ok ? response.json() : null)
        .then(data => restore(data?.view)).catch(() => {});
    }
    window.addEventListener('pageshow', event => { if (event.persisted) save(null); });
    return;
  }

  let leavingWorksheet = false;
  const remember = () => {
    if (leavingWorksheet) return;
    const answers = page[2] ? page[2] === 'answers' : /answers$/.test(location.hash);
    save(page[1] + '.html' + (answers ? '#answers' : ''));
  };
  remember();
  window.addEventListener('hashchange', remember);
  window.addEventListener('pagehide', remember);
  window.addEventListener('pageshow', () => { leavingWorksheet = false; remember(); });
  // Existing question/answer tabs use replaceState, which emits no hashchange.
  document.addEventListener('click', event => {
    const link = event.target?.closest?.('a[href]');
    if (link && (!link.target || link.target === '_self')) {
      try {
        const target = new URL(link.href, location.href);
        if (target.origin !== location.origin || !/^\/materials\/true-false\/hold-out-on-handouts\/set-[12](?:-print-(?:questions|answers))?\.html$/.test(target.pathname)) {
          leavingWorksheet = true;
          save(null);
          return;
        }
      } catch {}
    }
    queueMicrotask(remember);
  });
  document.addEventListener('keydown', () => queueMicrotask(remember));
})();
