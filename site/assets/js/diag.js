/* elyaweb — tiny safety net. Loads first. If any script error happens, content is shown anyway (rv-off).
   Open any page with ?debug=1 to see errors and browser info on screen (nothing is sent anywhere). */
(function(){
  var H = document.documentElement, errs = [], on = false;
  try { on = /[?&]debug=1/.test(location.search); } catch (e) {}
  function show(){
    if (!on || !document.body) return;
    var b = document.getElementById('elya-diag');
    if (!b){ b = document.createElement('pre'); b.id = 'elya-diag';
      b.style.cssText = 'position:fixed;left:8px;right:8px;bottom:8px;z-index:99999;max-height:45vh;overflow:auto;margin:0;padding:10px;background:#fff;color:#000;font:12px/1.4 monospace;white-space:pre-wrap;direction:ltr;text-align:left;border-radius:8px;opacity:1';
      document.body.appendChild(b); }
    b.textContent = 'elyaweb debug\n' + navigator.userAgent + '\nclass: ' + H.className + '\nviewport: ' + innerWidth + 'x' + innerHeight +
      '\nerrors: ' + (errs.length ? '\n- ' + errs.join('\n- ') : 'none');
  }
  // page-to-page transitions: only in Chromium (Chrome, Edge, Samsung Internet). Apple's WebKit (every iPhone browser, Safari on Mac)
  // still has open bugs with them (black flashes, a page left frozen after going back), so there the pages simply load.
  try {
    var ua = navigator.userAgent, ios = /iP(hone|od|ad)/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
    if (ios) H.className += ' ios';
    if (!ios && /Chrome\/|Chromium|Edg\//.test(ua) && !(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches)) {
      var vt = document.createElement('style'); vt.textContent = '@view-transition{navigation:auto}'; (document.head || H).appendChild(vt);
    }
  } catch (e) {}
  window.__elyaDiag = function(m){ errs.push(String(m).slice(0, 300)); H.className += ' rv-off'; show(); };
  window.addEventListener('error', function(e){ window.__elyaDiag((e.message || 'error') + (e.filename ? ' @ ' + e.filename.split('/').pop() + ':' + e.lineno : '')); }, true);
  window.addEventListener('unhandledrejection', function(e){ window.__elyaDiag('promise: ' + (e.reason && e.reason.message || e.reason)); });
  window.addEventListener('load', function(){ setTimeout(show, 1500); });
})();
