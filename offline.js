/* Quiz Patente 5.0 - offline moderno + coda sincronizzazione schede/progressi.
   Non aggiunge pulsanti/banner all'app. La sincronizzazione online esistente resta. */
(function () {
  'use strict';
  var DB = 'https://quizpatente4-default-rtdb.europe-west1.firebasedatabase.app/qp40';
  var QUEUE_KEY = 'qp_offline_queue_v1';
  var LOCAL_USERS_KEY = 'qp_local_users_v1';
  var sending = false;

  function norm(x) { return String(x || '').trim().toLowerCase().replace(/\s+/g, '_'); }
  function parse(key, fallback) {
    try { var v = JSON.parse(localStorage.getItem(key) || 'null'); return v == null ? fallback : v; }
    catch (e) { return fallback; }
  }
  function save(key, value) { try { localStorage.setItem(key, JSON.stringify(value)); } catch (e) {} }
  function userKey() {
    return norm(localStorage.getItem('qp_link_user') || localStorage.getItem('qp_name_user') ||
      localStorage.getItem('qp_link_key') || localStorage.getItem('qp_current_user') || '');
  }
  function clean(value, depth) {
    if (!value || depth > 8) return value;
    if (Array.isArray(value)) return value.map(function (v) { return clean(v, depth + 1); });
    if (typeof value === 'object') {
      var out = {};
      Object.keys(value).forEach(function (k) {
        if (/token|password|secret/i.test(k)) return;
        out[k] = clean(value[k], depth + 1);
      });
      return out;
    }
    return value;
  }
  function collect() {
    var key = userKey();
    if (!key) return null;
    var all = [], progress = {};
    ['qp_local_db', 'qp40_v4'].forEach(function (storeKey) {
      var d = parse(storeKey, {});
      if (!d || typeof d !== 'object') return;
      (d.exams || []).forEach(function (e) { if (e) all.push(e); });
      ['progress', 'answers', 'stats', 'topicProgress', 'completed'].forEach(function (field) {
        if (d[field] != null) progress[storeKey + '_' + field] = clean(d[field], 0);
      });
      if (d.users && d.users[key]) progress[storeKey + '_user'] = clean(d.users[key], 0);
      if (d.progress && d.progress[key]) progress[storeKey + '_userProgress'] = clean(d.progress[key], 0);
    });
    var seen = {}, rows = [];
    all.forEach(function (e) {
      var id = String(e.id || e.created_at || e.date || JSON.stringify(e));
      if (seen[id]) return;
      seen[id] = 1;
      rows.push({
        id: e.id || '',
        date: e.created_at || e.date || '',
        license: e.license_name || e.license_id || e.license || 'B',
        errors: e.wrong != null ? e.wrong : (e.errors || 0),
        correct: e.correct || 0,
        count: e.count || 30,
        passed: !!e.passed,
        items: e.items || []
      });
    });
    return { key: key, exams: rows, progress: progress, updatedAt: new Date().toISOString() };
  }
  function hash(text) {
    var h = 0;
    for (var i = 0; i < text.length; i++) h = ((h << 5) - h + text.charCodeAt(i)) | 0;
    return String(h) + ':' + text.length;
  }
  function mirrorLocal(data) {
    if (!data) return;
    var users = parse(LOCAL_USERS_KEY, {});
    if (!users || typeof users !== 'object' || Array.isArray(users)) users = {};
    var current = users[data.key] || {};
    var before = JSON.stringify((current.data || {}));
    current.data = current.data || {};
    current.data.exams = data.exams;
    current.data.progress = data.progress;
    current.updatedAt = data.updatedAt;
    users[data.key] = current;
    if (JSON.stringify(current.data) !== before) save(LOCAL_USERS_KEY, users);
  }
  function put(path, body) {
    return fetch(DB + path, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    }).then(function (res) {
      if (!res.ok) throw new Error('HTTP ' + res.status);
      return res;
    });
  }
  function trySync() {
    var data = collect();
    if (!data) return;
    mirrorLocal(data);
    var payload = JSON.stringify({ exams: data.exams, progress: data.progress });
    var h = hash(payload);
    var queue = parse(QUEUE_KEY, {});
    if (queue.key !== data.key || queue.hash !== h) {
      queue = { key: data.key, hash: h, pending: true, attempts: 0, updatedAt: data.updatedAt };
      save(QUEUE_KEY, queue);
    }
    if (!queue.pending || sending || !navigator.onLine) return;
    if (!data.exams.length && !Object.keys(data.progress).length) {
      queue.pending = false; queue.sentAt = new Date().toISOString(); save(QUEUE_KEY, queue); return;
    }
    sending = true;
    queue.attempts = (queue.attempts || 0) + 1;
    queue.lastAttemptAt = new Date().toISOString();
    save(QUEUE_KEY, queue);
    var jobs = [];
    if (data.exams.length) jobs.push(put('/users/' + encodeURIComponent(data.key) + '/data/exams.json', data.exams));
    if (Object.keys(data.progress).length) jobs.push(put('/users/' + encodeURIComponent(data.key) + '/data/progress.json', data.progress));
    Promise.all(jobs).then(function () {
      var latest = collect();
      var latestHash = latest ? hash(JSON.stringify({ exams: latest.exams, progress: latest.progress })) : h;
      var q = parse(QUEUE_KEY, {});
      if (latestHash === h) {
        q.pending = false;
        q.sentAt = new Date().toISOString();
        delete q.lastError;
      } else {
        q.hash = latestHash; q.pending = true; q.updatedAt = new Date().toISOString();
      }
      save(QUEUE_KEY, q);
    }).catch(function (err) {
      var q = parse(QUEUE_KEY, {});
      q.pending = true;
      q.lastError = String(err && err.message || err);
      save(QUEUE_KEY, q);
    }).then(function () { sending = false; });
  }

  window.QPOffline = {
    syncNow: trySync,
    queue: function () { return parse(QUEUE_KEY, {}); },
    localUser: function (key) {
      var users = parse(LOCAL_USERS_KEY, {});
      return users && users[norm(key)] || null;
    }
  };

  if ('serviceWorker' in navigator && location.protocol.indexOf('http') === 0) {
    var hadController = !!navigator.serviceWorker.controller;
    var reloading = false;
    navigator.serviceWorker.addEventListener('controllerchange', function () {
      if (hadController && !reloading) { reloading = true; location.reload(); }
    });
    window.addEventListener('load', function () {
      navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).then(function (reg) {
        function update() { if (navigator.onLine) reg.update().catch(function () {}); }
        update();
        window.addEventListener('online', update);
        document.addEventListener('visibilitychange', function () {
          if (!document.hidden) update();
        });
        if (reg.waiting) reg.waiting.postMessage({ type: 'SKIP_WAITING' });
        reg.addEventListener('updatefound', function () {
          var worker = reg.installing;
          if (!worker) return;
          worker.addEventListener('statechange', function () {
            if (worker.state === 'installed' && navigator.serviceWorker.controller) {
              worker.postMessage({ type: 'SKIP_WAITING' });
            }
          });
        });
      }).catch(function () {});
    });
  }

  window.addEventListener('online', trySync);
  document.addEventListener('visibilitychange', function () { if (!document.hidden) trySync(); });
  setInterval(trySync, 10000);
  setTimeout(trySync, 1500);
})();
