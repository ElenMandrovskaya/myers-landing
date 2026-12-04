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

  /* Texts per page language (<html lang>); English is the fallback. */
  var TEXTS = {
    en: {
      region: 'Cookie consent', title: 'We value your privacy',
      text: 'We use essential cookies to make this site work. With your consent, we’d also like to use analytics and marketing cookies to understand how the site is used and to improve it. You can change your choice at any time.',
      more: 'Learn more', settings: 'Settings', reject: 'Reject all', accept: 'Accept all',
      modalTitle: 'Cookie settings', close: 'Close', save: 'Save choices',
      lead: 'Choose which cookies we may use. Essential cookies are always on because the site can’t work without them. Details are in our ', policy: 'Privacy Policy',
      necessary: 'Essential', necessaryText: 'Needed for basic functions such as remembering this choice. Always active.',
      analytics: 'Analytics', analyticsText: 'Help us understand how visitors use the site so we can improve it. Data is aggregated.',
      marketing: 'Marketing', marketingText: 'Used to measure our campaigns and show you relevant Myers ads on other platforms.'
    },
    cs: {
      region: 'Souhlas s cookies', title: 'Vážíme si vašeho soukromí',
      text: 'Používáme nezbytné cookies, aby tento web fungoval. S vaším souhlasem bychom rádi používali také analytické a marketingové cookies, abychom zjistili, jak se web používá, a mohli jej zlepšovat. Své rozhodnutí můžete kdykoli změnit.',
      more: 'Více informací', settings: 'Nastavení', reject: 'Odmítnout vše', accept: 'Přijmout vše',
      modalTitle: 'Nastavení cookies', close: 'Zavřít', save: 'Uložit výběr',
      lead: 'Vyberte, které cookies smíme používat. Nezbytné cookies jsou vždy zapnuté, protože bez nich web nemůže fungovat. Podrobnosti najdete v našich ', policy: 'Zásadách ochrany osobních údajů',
      necessary: 'Nezbytné', necessaryText: 'Potřebné pro základní funkce, například zapamatování této volby. Vždy aktivní.',
      analytics: 'Analytické', analyticsText: 'Pomáhají nám pochopit, jak návštěvníci web používají, abychom jej mohli zlepšovat. Data jsou agregovaná.',
      marketing: 'Marketingové', marketingText: 'Slouží k měření našich kampaní a k zobrazování relevantní reklamy Myers na jiných platformách.'
    },
    de: {
      region: 'Cookie-Einwilligung', title: 'Ihre Privatsphäre ist uns wichtig',
      text: 'Wir verwenden notwendige Cookies, damit diese Website funktioniert. Mit Ihrer Einwilligung möchten wir außerdem Analyse- und Marketing-Cookies einsetzen, um zu verstehen, wie die Website genutzt wird, und sie zu verbessern. Sie können Ihre Auswahl jederzeit ändern.',
      more: 'Mehr erfahren', settings: 'Einstellungen', reject: 'Alle ablehnen', accept: 'Alle akzeptieren',
      modalTitle: 'Cookie-Einstellungen', close: 'Schließen', save: 'Auswahl speichern',
      lead: 'Wählen Sie, welche Cookies wir verwenden dürfen. Notwendige Cookies sind immer aktiv, da die Website ohne sie nicht funktioniert. Details finden Sie in unserer ', policy: 'Datenschutzerklärung',
      necessary: 'Notwendig', necessaryText: 'Für Grundfunktionen erforderlich, etwa um diese Auswahl zu speichern. Immer aktiv.',
      analytics: 'Analyse', analyticsText: 'Helfen uns zu verstehen, wie Besucher die Website nutzen, damit wir sie verbessern können. Die Daten sind aggregiert.',
      marketing: 'Marketing', marketingText: 'Dienen der Messung unserer Kampagnen und der Anzeige relevanter Myers-Werbung auf anderen Plattformen.'
    }
  };
  var L = TEXTS[(document.documentElement.lang || 'en').slice(0, 2)] || TEXTS.en;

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
      '<div class="cookie" role="region" aria-label="' + L.region + '">' +
        '<div class="cookie__text">' +
          '<strong>' + L.title + '</strong>' +
          '<p>' + L.text + ' <a href="privacy.html#cookies">' + L.more + '</a></p>' +
        '</div>' +
        '<div class="cookie__actions">' +
          '<button type="button" class="btn btn--ghost btn--sm" data-c="settings">' + L.settings + '</button>' +
          '<button type="button" class="btn btn--ghost btn--sm" data-c="reject">' + L.reject + '</button>' +
          '<button type="button" class="btn btn--gold btn--sm" data-c="accept">' + L.accept + '</button>' +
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
            '<h2 id="cookie-modal-title">' + L.modalTitle + '</h2>' +
            '<button type="button" class="cookie-modal__close" data-c="close" aria-label="' + L.close + '">×</button>' +
          '</div>' +
          '<p class="cookie-modal__lead">' + L.lead + '<a href="privacy.html#cookies">' + L.policy + '</a>.</p>' +
          row('necessary', L.necessary, L.necessaryText, true) +
          row('analytics', L.analytics, L.analyticsText, false) +
          row('marketing', L.marketing, L.marketingText, false) +
          '<div class="cookie-modal__foot">' +
            '<button type="button" class="btn btn--ghost btn--sm" data-c="reject">' + L.reject + '</button>' +
            '<button type="button" class="btn btn--ghost btn--sm" data-c="save">' + L.save + '</button>' +
            '<button type="button" class="btn btn--gold btn--sm" data-c="accept">' + L.accept + '</button>' +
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
