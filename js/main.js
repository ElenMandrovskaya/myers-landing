(function () {
  'use strict';

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  /* ---------- Header: background on scroll ---------- */
  var header = $('.header');
  function onScroll() { header.classList.toggle('is-scrolled', window.scrollY > 24); }
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  /* ---------- "Back to top" and logo: the #top anchor is the fixed header, so scroll explicitly ---------- */
  document.addEventListener('click', function (e) {
    var a = e.target.closest('a[href="#top"]');
    if (!a) return;
    e.preventDefault();
    window.scrollTo({ top: 0, behavior: reduceMotion ? 'auto' : 'smooth' });
    if (history.replaceState) history.replaceState(null, '', location.pathname + location.search);
  });

  /* ---------- Active nav link ---------- */
  var navLinks = $$('.nav a');
  if ('IntersectionObserver' in window) {
    var navObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        navLinks.forEach(function (a) { a.classList.toggle('is-active', a.getAttribute('href') === '#' + e.target.id); });
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    $$('main section[id]').forEach(function (s) { navObserver.observe(s); });
  }

  /* ---------- Mobile menu ---------- */
  var burger = $('.burger');
  function setMenu(open) {
    document.body.classList.toggle('menu-open', open);
    burger.setAttribute('aria-expanded', String(open));
    burger.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  }
  burger.addEventListener('click', function () { setMenu(!document.body.classList.contains('menu-open')); });
  $$('.mobile-menu a').forEach(function (a) { a.addEventListener('click', function () { setMenu(false); }); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') setMenu(false); });

  /* ---------- Film background in the "Built for the way you live" block: loads and plays only while visible ---------- */
  var whyVideo = $('.why__video');
  var saveData = navigator.connection && navigator.connection.saveData;
  if (whyVideo && !reduceMotion && !saveData && 'IntersectionObserver' in window) {
    var loaded = false;
    whyVideo.addEventListener('timeupdate', function () {
      var left = whyVideo.duration - whyVideo.currentTime;
      whyVideo.classList.toggle('is-on', whyVideo.currentTime > 0.1 && left > 1.2);
    });
    new IntersectionObserver(function (entries) {
      if (entries[0].isIntersecting) {
        if (!loaded) {
          loaded = true;
          whyVideo.src = window.matchMedia('(max-width: 767px)').matches ? whyVideo.dataset.srcM : whyVideo.dataset.src;
        }
        whyVideo.play().catch(function () {});
      } else if (loaded) {
        whyVideo.pause();
      }
    }, { threshold: 0.15 }).observe(whyVideo.parentNode);
  }

  /* ---------- Reveal on scroll ---------- */
  var revealEls = $$('[data-reveal]');
  if ('IntersectionObserver' in window && !reduceMotion) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); }
      });
    }, { rootMargin: '0px 0px -10% 0px', threshold: 0.08 });
    revealEls.forEach(function (el) { io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add('is-in'); });
  }

  /* ---------- Statement: words light up while scrolling ---------- */
  $$('[data-words]').forEach(function (el) {
    var walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    var nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(function (node) {
      var frag = document.createDocumentFragment();
      node.textContent.split(/(\s+)/).forEach(function (part) {
        if (!part) return;
        if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(part)); return; }
        var span = document.createElement('span');
        span.className = 'w';
        span.textContent = part;
        frag.appendChild(span);
      });
      node.parentNode.replaceChild(frag, node);
    });
    var words = $$('.w', el);
    if (reduceMotion) { words.forEach(function (w) { w.classList.add('is-lit'); }); return; }
    function update() {
      var r = el.getBoundingClientRect();
      var vh = window.innerHeight;
      var p = (vh * 0.85 - r.top) / (r.height + vh * 0.35);
      p = Math.max(0, Math.min(1, p));
      var lit = Math.round(p * words.length);
      words.forEach(function (w, i) { w.classList.toggle('is-lit', i < lit); });
    }
    update();
    window.addEventListener('scroll', update, { passive: true });
    window.addEventListener('resize', update);
  });

  /* ---------- Sliders (crossfade, swipe, tabs with progress) ---------- */
  var AUTOPLAY = 7000;
  $$('[data-slider]').forEach(function (root) {
    var track = $('.slider__track', root);
    var slides = $$('.slide', root);
    var tabs = $$('.tab', root);
    var index = 0, timer = null, visible = false, hovered = false;
    root.style.setProperty('--autoplay', AUTOPLAY + 'ms');

    function setActive(i) {
      index = (i + slides.length) % slides.length;
      slides.forEach(function (s, k) { s.classList.toggle('is-active', k === index); s.setAttribute('aria-hidden', String(k !== index)); });
      tabs.forEach(function (t, k) {
        t.classList.toggle('is-done', k < index);
        t.classList.remove('is-active');
        t.setAttribute('aria-selected', String(k === index));
      });
      void tabs[index].offsetWidth; // restart progress animation
      tabs[index].classList.add('is-active');
      schedule();
    }
    function schedule() {
      clearTimeout(timer);
      var paused = !visible || hovered || reduceMotion;
      root.classList.toggle('is-paused', paused);
      if (!paused) timer = setTimeout(function () { setActive(index + 1); }, AUTOPLAY);
    }

    tabs.forEach(function (t, i) { t.addEventListener('click', function () { setActive(i); }); });
    $('[data-prev]', root).addEventListener('click', function () { setActive(index - 1); });
    $('[data-next]', root).addEventListener('click', function () { setActive(index + 1); });
    root.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') setActive(index + 1);
      if (e.key === 'ArrowLeft') setActive(index - 1);
    });

    // swipe
    var x0 = null, y0 = null;
    track.addEventListener('pointerdown', function (e) { x0 = e.clientX; y0 = e.clientY; });
    track.addEventListener('pointerup', function (e) {
      if (x0 === null) return;
      var dx = e.clientX - x0, dy = e.clientY - y0;
      if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy)) setActive(index + (dx < 0 ? 1 : -1));
      x0 = null;
    });
    track.addEventListener('pointercancel', function () { x0 = null; });

    var vp = $('.slider__viewport', root);
    if (window.matchMedia('(hover: hover)').matches) {
      vp.addEventListener('mouseenter', function () { hovered = true; schedule(); });
      vp.addEventListener('mouseleave', function () { hovered = false; schedule(); });
    }
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) { visible = entries[0].isIntersecting; schedule(); }, { threshold: 0.35 }).observe(root);
    }
    setActive(0);
  });

  /* ---------- Film lightbox ---------- */
  var lightbox = $('#film');
  if (lightbox) {
    var lbVideo = $('video', lightbox);
    var lastFocus = null;
    function openFilm() {
      lastFocus = document.activeElement;
      lightbox.hidden = false;
      requestAnimationFrame(function () { lightbox.classList.add('is-open'); });
      document.body.style.overflow = 'hidden';
      lbVideo.currentTime = 0;
      lbVideo.play().catch(function () {});
      $('.lightbox__close', lightbox).focus();
    }
    function closeFilm() {
      lbVideo.pause();
      lightbox.classList.remove('is-open');
      document.body.style.overflow = '';
      setTimeout(function () { lightbox.hidden = true; }, 400);
      if (lastFocus) lastFocus.focus();
    }
    $$('[data-film-open]').forEach(function (b) { b.addEventListener('click', openFilm); });
    $('[data-film-close]', lightbox).addEventListener('click', closeFilm);
    lightbox.addEventListener('click', function (e) { if (e.target === lightbox) closeFilm(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !lightbox.hidden) closeFilm(); });
  }

  /* ---------- Contact form ---------- */
  var form = $('#contact-form');
  if (form) {
    var status = $('.form__status', form);
    var openedAt = Date.now();
    function say(msg, ok) { status.textContent = msg; status.className = 'form__status ' + (ok ? 'is-ok' : 'is-error'); }
    form.addEventListener('change', function (e) { if (e.target.name === 'consent') e.target.closest('.check').classList.remove('is-invalid'); });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      /* spam: hidden trap field filled, or submitted faster than a person can (<3 s after page load) -> pretend success, send nothing */
      var trap = form.elements.hp_contact;
      if ((trap && trap.value) || Date.now() - openedAt < 3000) { form.reset(); say(form.dataset.msgOk, true); return; }
      var consent = form.elements.consent;
      if (consent && !consent.checked) { consent.closest('.check').classList.add('is-invalid'); say(form.dataset.msgConsent, false); consent.focus(); return; }
      if (!form.checkValidity()) { say(form.dataset.msgInvalid, false); form.reportValidity(); return; }
      var btn = $('button[type=submit]', form);
      btn.disabled = true;
      var data = new FormData(form);
      var v = function (k) { return String(data.get(k) || '').trim(); };
      var esc = function (t) { return t.replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
      var table = function (rows) { return '<table cellpadding="0" cellspacing="0">' + rows.map(function (r) { return row(r[0], r[1]); }).join('') + '</table>'; };
      var G = '#DB9D55', row = function (k, val) { return '<tr><td style="padding:10px 18px 10px 0;color:#85838A;font-size:13px;vertical-align:top;white-space:nowrap;">' + esc(k) + '</td><td style="padding:10px 0;color:#F7F6F6;font-size:15px;line-height:1.5;vertical-align:top;word-break:break-word;">' + esc(val || '—') + '</td></tr>'; };
      var h3 = function (t) { return '<div style="margin:26px 0 6px;padding-top:22px;border-top:1px solid #2A2D33;color:' + G + ';font-size:12px;font-weight:bold;letter-spacing:.14em;text-transform:uppercase;">' + t + '</div>'; };
      var html = '<div style="padding:28px 12px;background:#060709;font-family:Arial,Helvetica,sans-serif;"><div style="max-width:640px;margin:auto;background:#0C0E11;border:1px solid #2A2D33;border-radius:16px;overflow:hidden">' +
        '<div style="padding:30px 32px;background:#060709;border-bottom:3px solid ' + G + '"><div style="color:#F4C584;font-size:26px;font-weight:bold;letter-spacing:.32em;">MYERS</div>' +
        '<div style="color:#F7F6F6;font-size:18px;margin-top:14px;">New contact request</div><div style="color:#85838A;font-size:13px;margin-top:6px;">Where comfort meets intelligence.</div></div>' +
        '<div style="padding:8px 32px 30px">' + h3('Customer') +
        table([['Name', v('name')], ['Email', v('email')], ['Phone', v('phone')]]) +
        h3('Message') + '<div style="color:#F7F6F6;font-size:15px;line-height:1.6;white-space:pre-wrap;word-break:break-word;">' + esc(v('message') || '—') + '</div>' +
        h3('Details') +
        table([['Consent to data processing', data.get('consent') ? 'Yes (GDPR), given ' + new Date().toISOString() : 'No'], ['Language', v('language')], ['Page', location.href], ['Referrer', document.referrer], ['E-shop', form.dataset.eshop]]) +
        '</div></div></div>';
      var body = new URLSearchParams();
      body.set('subject', 'Contact request: ' + v('name') + ' \u2014 Myers landing');
      body.set('body', html);
      fetch(form.action, { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded;charset=UTF-8' }, body: body.toString(), credentials: 'omit', cache: 'no-store' })
        .then(function (r) { if (!r.ok) throw new Error(r.status); form.reset(); say(form.dataset.msgOk, true); })
        .catch(function () { say(form.dataset.msgError, false); })
        .then(function () { btn.disabled = false; });
    });
  }

  /* ---------- Language switcher: remember the choice ---------- */
  document.addEventListener('click', function (e) {
    var a = e.target.closest('.lang a');
    if (a) { try { localStorage.setItem('myers-lang', a.getAttribute('hreflang')); } catch (err) {} }
  });

  /* ---------- Footer year ---------- */
  $$('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });
})();
