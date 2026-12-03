/* Myers cookie consent
 * - Shows a banner until the visitor makes a choice (Accept all / Reject all / Settings).
 * - Choice is stored in localStorage under "myers-consent" (no cookie is set for it).
 * - Any element with [data-cookie-settings] reopens the settings dialog.
 * - Scripts that need consent are written as:
 *     <script type="text/plain" data-consent="analytics" src="..."></script>
 *     <script type="text/plain" data-consent="marketing">...inline code...</script>
 *   and are only executed after the visitor allows that category.
 * - Other code can listen for:  window.addEventListener('myers:consent', e => e.detail)
 */
(function () {
  'use strict';
  var KEY = 'myers-consent';
  var VERSION = 1; // bump to ask everyone again (e.g. after adding a new tool)
  var banner, dialog;

  function read() {
    try {
      var c = JSON.parse(localStorage.getItem(KEY));
      return c && c.v === VERSION ? c : null;
    } catch (e) { return null; }
  }

  function save(analytics, marketing) {
    var c = { v: VERSION, necessary: true, analytics: !!analytics, marketing: !!marketing, date: new Date().toISOString() };
    try { localStorage.setItem(KEY, JSON.stringify(c)); } catch (e) {}
    apply(c);
    hideBanner();
    if (dialog && dialog.open) dialog.close();
    return c;
  }

  function apply(c) {
    window.myersConsent = c;
    document.querySelectorAll('script[type="text/plain"][data-consent]').forEach(function (old) {
      if (!c[old.getAttribute('data-consent')]) return;
      var s = document.createElement('script');
      Array.prototype.forEach.call(old.attributes, function (a) {
        if (a.name !== 'type' && a.name !== 'data-consent') s.setAttribute(a.name, a.value);
      });
      if (!old.src) s.text = old.text;
      old.parentNode.replaceChild(s, old);
    });
    window.dispatchEvent(new CustomEvent('myers:consent', { detail: c }));
  }

  function el(html) {
    var t = document.createElement('template');
    t.innerHTML = html.trim();
    return t.content.firstChild;
  }

  function buildBanner() {
    banner = el(
      '<div class="cookie" role="region" aria-label="Cookie consent">' +
        '<div class="cookie__text">' +
          '<strong>We value your privacy</strong>' +
          '<p>We use essential cookies to make this site work. With your consent, we’d also like to use analytics and marketing cookies to understand how the site is used and to improve it. You can change your choice at any time. <a href="privacy.html#cookies">Learn more</a></p>' +
        '</div>' +
        '<div class="cookie__actions">' +
          '<button type="button" class="btn btn--ghost btn--sm" data-c="settings">Settings</button>' +
          '<button type="button" class="btn btn--ghost btn--sm" data-c="reject">Reject all</button>' +
          '<button type="button" class="btn btn--gold btn--sm" data-c="accept">Accept all</button>' +
        '</div>' +
      '</div>'
    );
    banner.addEventListener('click', function (e) {
      var b = e.target.closest('[data-c]');
      if (!b) return;
      var a = b.getAttribute('data-c');
      if (a === 'accept') save(true, true);
      if (a === 'reject') save(false, false);
      if (a === 'settings') openSettings();
    });
    document.body.appendChild(banner);
    requestAnimationFrame(function () { requestAnimationFrame(function () { banner.classList.add('is-in'); }); });
  }

  function hideBanner() {
    if (!banner) return;
    var b = banner;
    banner = null;
    b.classList.remove('is-in');
    setTimeout(function () { if (b.parentNode) b.parentNode.removeChild(b); }, 500);
  }

  function row(id, title, text, locked) {
    return '<label class="cookie-row">' +
      '<span class="cookie-row__text"><strong>' + title + '</strong><span>' + text + '</span></span>' +
      '<span class="switch"><input type="checkbox" name="' + id + '"' + (locked ? ' checked disabled' : '') + '><span class="switch__ui" aria-hidden="true"></span></span>' +
    '</label>';
  }

  function buildDialog() {
    dialog = el(
      '<dialog class="cookie-modal" aria-labelledby="cookie-modal-title">' +
        '<form method="dialog" class="cookie-modal__inner">' +
          '<div class="cookie-modal__head">' +
            '<h2 id="cookie-modal-title">Cookie settings</h2>' +
            '<button type="button" class="cookie-modal__close" data-c="close" aria-label="Close">×</button>' +
          '</div>' +
          '<p class="cookie-modal__lead">Choose which cookies we may use. Essential cookies are always on because the site can’t work without them. Details are in our <a href="privacy.html#cookies">Privacy Policy</a>.</p>' +
          row('necessary', 'Essential', 'Needed for basic functions such as remembering this choice. Always active.', true) +
          row('analytics', 'Analytics', 'Help us understand how visitors use the site so we can improve it. Data is aggregated.', false) +
          row('marketing', 'Marketing', 'Used to measure our campaigns and show you relevant Myers ads on other platforms.', false) +
          '<div class="cookie-modal__foot">' +
            '<button type="button" class="btn btn--ghost btn--sm" data-c="reject">Reject all</button>' +
            '<button type="button" class="btn btn--ghost btn--sm" data-c="save">Save choices</button>' +
            '<button type="button" class="btn btn--gold btn--sm" data-c="accept">Accept all</button>' +
          '</div>' +
        '</form>' +
      '</dialog>'
    );
    dialog.addEventListener('click', function (e) {
      if (e.target === dialog) { dialog.close(); return; } // click on backdrop
      var b = e.target.closest('[data-c]');
      if (!b) return;
      var a = b.getAttribute('data-c');
      var f = dialog.querySelector('form');
      if (a === 'close') dialog.close();
      if (a === 'accept') save(true, true);
      if (a === 'reject') save(false, false);
      if (a === 'save') save(f.analytics.checked, f.marketing.checked);
    });
    document.body.appendChild(dialog);
  }

  function openSettings() {
    if (!dialog) buildDialog();
    var c = read() || {};
    var f = dialog.querySelector('form');
    f.analytics.checked = !!c.analytics;
    f.marketing.checked = !!c.marketing;
    if (typeof dialog.showModal === 'function') dialog.showModal();
    else dialog.setAttribute('open', '');
  }

  document.addEventListener('click', function (e) {
    var t = e.target.closest('[data-cookie-settings]');
    if (!t) return;
    e.preventDefault();
    openSettings();
  });

  var stored = read();
  if (stored) apply(stored);
  else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', buildBanner);
  else buildBanner();

  window.MyersCookies = { open: openSettings, get: read };
})();
