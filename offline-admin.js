/* Quiz Patente 5.0 Admin - utenti locali, Esporta/Importa USB, cache offline.
   Aggiuntivo: non cancella e non sostituisce la sincronizzazione online esistente. */
(function () {
  'use strict';
  var LOCAL_KEY = 'qp_local_users_v1';
  var DELETED_KEY = 'qp_local_deleted_v1';
  var pendingImport = null;

  function norm(x) { return String(x || '').trim().toLowerCase().replace(/\s+/g, '_'); }
  function parse(key, fallback) {
    try { var v = JSON.parse(localStorage.getItem(key) || 'null'); return v == null ? fallback : v; }
    catch (e) { return fallback; }
  }
  function save(key, value) { try { localStorage.setItem(key, JSON.stringify(value)); } catch (e) {} }
  function clone(v) { return v == null ? v : JSON.parse(JSON.stringify(v)); }
  function isObj(v) { return v && typeof v === 'object' && !Array.isArray(v); }
  function el(id) { return document.getElementById(id); }
  function setMsg(text) {
    var m = el('qpSyncMsg'); if (m) m.textContent = text;
    var old = el('msg'); if (old && text) old.textContent = text;
  }
  function examId(e) {
    return String((e && (e.id || e.created_at || e.date)) || JSON.stringify(e));
  }
  function mergeExams(a, b) {
    var seen = {}, out = [];
    (a || []).concat(b || []).forEach(function (e) {
      if (!e) return;
      var id = examId(e);
      if (seen[id]) return;
      seen[id] = 1; out.push(clone(e));
    });
    return out;
  }
  function mergeDeep(current, incoming) {
    if (current == null) return clone(incoming);
    if (incoming == null) return clone(current);
    if (Array.isArray(current) && Array.isArray(incoming)) {
      var seen = {}, out = [];
      current.concat(incoming).forEach(function (v) {
        var id = JSON.stringify(v);
        if (!seen[id]) { seen[id] = 1; out.push(clone(v)); }
      });
      return out;
    }
    if (isObj(current) && isObj(incoming)) {
      var result = clone(current);
      Object.keys(incoming).forEach(function (k) {
        result[k] = mergeDeep(result[k], incoming[k]);
      });
      return result;
    }
    if (typeof current === 'number' && typeof incoming === 'number') return Math.max(current, incoming);
    return current === '' ? incoming : current;
  }
  function mergeUser(current, incoming) {
    if (!current) return clone(incoming);
    if (!incoming) return clone(current);
    var out = clone(current);
    Object.keys(incoming).forEach(function (k) {
      if (k === 'data') return;
      if (out[k] == null || out[k] === '') out[k] = clone(incoming[k]);
    });
    out.data = out.data || {};
    var incData = incoming.data || {};
    out.data.exams = mergeExams(out.data.exams, incData.exams);
    Object.keys(incData).forEach(function (k) {
      if (k !== 'exams') out.data[k] = mergeDeep(out.data[k], incData[k]);
    });
    return out;
  }
  function localUsers() {
    var v = parse(LOCAL_KEY, {});
    return isObj(v) ? v : {};
  }
  function saveLocalUsers(users) { save(LOCAL_KEY, users || {}); }
  function deletedUsers() {
    var v = parse(DELETED_KEY, {});
    return isObj(v) ? v : {};
  }
  function appLocalData(users) {
    var key = norm(localStorage.getItem('qp_link_user') || localStorage.getItem('qp_name_user') || '');
    if (!key) return users;
    ['qp_local_db', 'qp40_v4'].forEach(function (storeKey) {
      var d = parse(storeKey, {});
      if (!isObj(d)) return;
      var exams = d.exams || [];
      var progress = {};
      ['progress', 'answers', 'stats', 'topicProgress'].forEach(function (f) {
        if (d[f] != null) progress[storeKey + '_' + f] = d[f];
      });
      if (!exams.length && !Object.keys(progress).length) return;
      users[key] = mergeUser(users[key] || { username: key }, {
        username: key,
        data: { exams: exams, progress: progress }
      });
    });
    return users;
  }
  function allUsers() {
    var users = {};
    var local = localUsers();
    Object.keys(local).forEach(function (k) { users[norm(k)] = clone(local[k]); });
    if (typeof USERS !== 'undefined' && isObj(USERS)) {
      Object.keys(USERS).forEach(function (k) {
        users[norm(k)] = mergeUser(users[norm(k)], USERS[k]);
      });
    }
    return appLocalData(users);
  }
  function injectIntoAppStores(users) {
    ['qp_local_db', 'qp40_v4'].forEach(function (storeKey) {
      var d = parse(storeKey, {});
      if (!isObj(d)) d = {};
      d.users = isObj(d.users) ? d.users : {};
      Object.keys(users).forEach(function (k) {
        var u = users[k] || {};
        var current = d.users[k] || {};
        d.users[k] = mergeDeep(current, {
          username: k,
          name: u.name || ((u.firstName || '') + ' ' + (u.lastName || '')).trim(),
          firstName: u.firstName || '',
          lastName: u.lastName || '',
          blocked: !!u.blocked
        });
      });
      var linkKey = norm(localStorage.getItem('qp_link_user') || localStorage.getItem('qp_name_user') || '');
      if (linkKey && users[linkKey] && users[linkKey].data) {
        d.exams = mergeExams(d.exams, users[linkKey].data.exams);
      }
      save(storeKey, d);
    });
  }
  function applyUsers(users, pushOnline) {
    var local = localUsers();
    Object.keys(users).forEach(function (k) {
      local[k] = mergeUser(local[k], users[k]);
    });
    saveLocalUsers(local);
    if (typeof USERS !== 'undefined') {
      Object.keys(local).forEach(function (k) {
        USERS[k] = mergeUser(USERS[k], local[k]);
      });
    }
    injectIntoAppStores(local);
    if (typeof render === 'function') render();
    if (pushOnline && navigator.onLine && typeof jput === 'function') {
      var jobs = Object.keys(users).map(function (k) {
        return jput('/users/' + encodeURIComponent(k) + '.json', USERS[k] || local[k]).catch(function () {});
      });
      Promise.all(jobs).then(function () {
        if (typeof vaultSync === 'function') vaultSync();
      });
    }
    return local;
  }
  function exportData() {
    var users = allUsers();
    var payload = {
      app: 'QuizPatente5.0',
      type: 'qp-sync',
      version: 1,
      exportedAt: new Date().toISOString(),
      users: users,
      deletedUsers: deletedUsers()
    };
    var blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    var a = document.createElement('a');
    var day = new Date().toISOString().slice(0, 10);
    a.href = URL.createObjectURL(blob);
    a.download = 'quiz-patente-dati-' + day + '.json';
    document.body.appendChild(a);
    a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
    setMsg('File dati scaricato: ' + Object.keys(users).length + ' allievi. Copialo sulla chiavetta USB.');
  }
  function showConfirm(payload) {
    pendingImport = payload;
    var users = payload.users || {};
    var current = allUsers();
    var nuovi = 0, esistenti = 0, schede = 0;
    Object.keys(users).forEach(function (k) {
      if (current[norm(k)]) esistenti++; else nuovi++;
      schede += ((users[k].data || {}).exams || []).length;
    });
    var text = 'Importare questo file? Allievi nuovi: ' + nuovi +
      '. Allievi gia presenti da unire senza cancellare: ' + esistenti +
      '. Schede nel file: ' + schede + '. Nessun dato presente verra cancellato.';
    var box = el('qpImportConfirm');
    var label = el('qpImportText');
    if (box && label) {
      label.textContent = text;
      box.style.display = 'flex';
    } else if (window.confirm(text)) {
      doImport();
    }
  }
  function doImport() {
    if (!pendingImport) return;
    var incoming = {};
    Object.keys(pendingImport.users || {}).forEach(function (k) {
      incoming[norm(k)] = pendingImport.users[k];
    });
    var deleted = deletedUsers();
    var incDeleted = pendingImport.deletedUsers || {};
    Object.keys(incDeleted).forEach(function (k) {
      var key = norm(k);
      if (!deleted[key] || String(incDeleted[k]) > String(deleted[key])) deleted[key] = incDeleted[k];
    });
    save(DELETED_KEY, deleted);
    applyUsers(incoming, true);
    pendingImport = null;
    var box = el('qpImportConfirm');
    if (box) box.style.display = 'none';
    setMsg('Importazione completata: dati uniti senza cancellare quelli presenti.');
  }
  function importFile(file) {
    if (!file) return;
    var reader = new FileReader();
    reader.onload = function () {
      try {
        var payload = JSON.parse(String(reader.result || ''));
        if (!payload || payload.type !== 'qp-sync' || !isObj(payload.users)) {
          setMsg('Questo file non e un file dati Quiz Patente valido.');
          return;
        }
        showConfirm(payload);
      } catch (e) {
        setMsg('File non leggibile: controlla di aver scelto il file dati giusto.');
      }
    };
    reader.readAsText(file);
  }
  function showLink(link) {
    var box = el('qpLinkBox');
    if (!box) {
      box = document.createElement('div');
      box.id = 'qpLinkBox';
      box.className = 'card';
      box.innerHTML = '<h2>Link personale allievo</h2>' +
        '<p>Copia questo link e mandalo all\'allievo:</p>' +
        '<input id="qpLinkInput" readonly style="width:100%;padding:10px;font-size:14px">';
      var main = document.querySelector('main');
      if (main) main.insertBefore(box, main.firstChild);
    }
    var input = el('qpLinkInput');
    if (input) { input.value = link; input.focus(); input.select(); }
    box.scrollIntoView({ behavior: 'smooth', block: 'center' });
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(link).catch(function () {});
    }
  }
  function cacheStatus() {
    var target = el('qpCacheStatus');
    if (!target) return;
    if (!('caches' in window)) {
      target.textContent = 'Cache offline: browser senza supporto service worker.';
      return;
    }
    caches.keys().then(function (keys) {
      var qp = keys.filter(function (k) { return k.indexOf('qp5-') === 0; });
      if (!qp.length) {
        target.textContent = 'Cache offline: non ancora pronta. Apri l\'app una volta con internet.';
        return;
      }
      return caches.open(qp[qp.length - 1]).then(function (cache) { return cache.keys(); })
        .then(function (requests) {
          var images = requests.filter(function (r) { return /\.(png|jpe?g|gif|svg|webp)$/i.test(new URL(r.url).pathname); }).length;
          target.textContent = 'Cache offline pronta: ' + requests.length + ' file salvati, di cui ' + images + ' figure.';
        });
    }).catch(function () {
      target.textContent = 'Cache offline: controllo non riuscito.';
    });
  }
  function registerSW() {
    if ('serviceWorker' in navigator && location.protocol.indexOf('http') === 0) {
      navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' })
        .then(function (reg) { if (navigator.onLine) reg.update().catch(function () {}); })
        .catch(function () {});
    }
  }
  function wrap(name, before, after) {
    var original = window[name];
    if (typeof original !== 'function' || original.__qpWrapped) return;
    var wrapped = function () {
      var args = arguments;
      if (before) before.apply(null, args);
      var result = original.apply(this, args);
      if (after) {
        if (result && typeof result.then === 'function') {
          return result.then(function (value) { after.apply(null, args); return value; },
            function (err) { after.apply(null, args); throw err; });
        }
        setTimeout(function () { after.apply(null, args); }, 350);
      }
      return result;
    };
    wrapped.__qpWrapped = true;
    window[name] = wrapped;
  }
  function syncLocalFromUSERS() {
    if (typeof USERS === 'undefined' || !isObj(USERS)) return;
    var local = localUsers();
    Object.keys(USERS).forEach(function (k) {
      local[norm(k)] = mergeUser(local[norm(k)], USERS[k]);
    });
    Object.keys(local).forEach(function (k) {
      USERS[k] = mergeUser(USERS[k], local[k]);
    });
    saveLocalUsers(local);
    injectIntoAppStores(local);
    if (typeof render === 'function') render();
    cacheStatus();
  }

  window.QPAdmin = {
    exportData: exportData,
    importFile: importFile,
    showLink: showLink,
    mergeUser: mergeUser,
    allUsers: allUsers,
    cacheStatus: cacheStatus
  };

  wrap('loadAll', null, syncLocalFromUSERS);
  wrap('createStudent', null, function () {
    syncLocalFromUSERS();
    if (!navigator.onLine) setMsg('Allievo salvato su questo PC. Si sincronizzera quando torna internet.');
  });
  wrap('deleteStudent', function (key) {
    var deleted = deletedUsers();
    deleted[norm(key)] = new Date().toISOString();
    save(DELETED_KEY, deleted);
    var local = localUsers();
    delete local[norm(key)];
    saveLocalUsers(local);
  }, syncLocalFromUSERS);
  ['setBlock', 'toggleBlock', 'blockStudent', 'resetStudent', 'resetProgress'].forEach(function (name) {
    wrap(name, null, syncLocalFromUSERS);
  });

  document.addEventListener('DOMContentLoaded', function () {
    registerSW();
    var exp = el('qpExportBtn');
    var imp = el('qpImportBtn');
    var file = el('qpImportFile');
    var yes = el('qpImportYes');
    var no = el('qpImportNo');
    if (exp) exp.addEventListener('click', exportData);
    if (imp && file) imp.addEventListener('click', function () { file.click(); });
    if (file) file.addEventListener('change', function () {
      importFile(file.files && file.files[0]);
      file.value = '';
    });
    if (yes) yes.addEventListener('click', doImport);
    if (no) no.addEventListener('click', function () {
      pendingImport = null;
      var box = el('qpImportConfirm');
      if (box) box.style.display = 'none';
      setMsg('Importazione annullata: nessun dato cambiato.');
    });
    setTimeout(syncLocalFromUSERS, 800);
    setTimeout(cacheStatus, 1500);
  });
})();
