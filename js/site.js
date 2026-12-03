(function () {
  'use strict';

  /* ---------- Sliders ---------- */
  document.querySelectorAll('.slider').forEach(function (slider) {
    var mask = slider.querySelector('.w-slider-mask');
    var slides = slider.querySelectorAll('.w-slide');
    var nav = slider.querySelector('.w-slider-nav');
    var prev = slider.querySelector('.w-slider-arrow-left');
    var next = slider.querySelector('.w-slider-arrow-right');
    var index = 0, timer = null;

    var dots = Array.prototype.map.call(slides, function (_, i) {
      var d = document.createElement('div');
      d.className = 'w-slider-dot';
      d.addEventListener('click', function () { go(i); restart(); });
      nav.appendChild(d);
      return d;
    });

    function go(i) {
      index = (i + slides.length) % slides.length;
      mask.scrollTo({ left: index * mask.clientWidth, behavior: 'smooth' });
    }
    function mark() {
      var i = Math.round(mask.scrollLeft / mask.clientWidth);
      index = i;
      dots.forEach(function (d, k) { d.classList.toggle('w-active', k === i); });
    }
    function restart() { clearInterval(timer); timer = setInterval(function () { go(index + 1); }, 10000); }

    mask.addEventListener('scroll', mark, { passive: true });
    if (prev) prev.addEventListener('click', function () { go(index - 1); restart(); });
    if (next) next.addEventListener('click', function () { go(index + 1); restart(); });
    mask.addEventListener('pointerdown', function () { clearInterval(timer); });
    mask.addEventListener('touchend', restart, { passive: true });
    mark();
    restart();
  });

  /* ---------- Burger menu ---------- */
  var burger = document.querySelector('.w-nav-button');
  var menu = document.querySelector('.w-nav-menu');
  if (burger && menu) {
    burger.addEventListener('click', function () { menu.classList.toggle('open'); });
    menu.querySelectorAll('a').forEach(function (a) {
      a.addEventListener('click', function () { menu.classList.remove('open'); });
    });
  }

  /* ---------- Contact modal ---------- */
  var modal = document.querySelector('.modal-wrapper');
  function setModal(open) { if (modal) modal.classList.toggle('open', open); }
  document.querySelectorAll('.contact-modal').forEach(function (el) {
    el.addEventListener('click', function (e) { e.preventDefault(); setModal(true); if (menu) menu.classList.remove('open'); });
  });
  if (modal) {
    modal.querySelector('.modal-overlay').addEventListener('click', function () { setModal(false); });
    modal.querySelector('.close-btn').addEventListener('click', function () { setModal(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') setModal(false); });
  }

  /* ---------- Contact form ---------- */
  var form = document.getElementById('email-form');
  if (form) {
    var done = document.querySelector('.w-form-done');
    var fail = document.querySelector('.w-form-fail');
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      done.classList.remove('show'); fail.classList.remove('show');
      fetch(form.action, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } })
        .then(function (r) { if (!r.ok) throw new Error(r.status); form.reset(); form.style.display = 'none'; done.classList.add('show'); })
        .catch(function () { fail.classList.add('show'); });
    });
  }

  /* ---------- Brand video: poster + play button, loads only on click ---------- */
  var video = document.getElementById('brand-video');
  if (video) {
    var wrap = video.closest('.brand-video');
    wrap.querySelector('.brand-video_play').addEventListener('click', function () {
      wrap.classList.add('is-playing');
      video.controls = true;
      video.play();
    });
  }

  /* ---------- Lottie arrow ---------- */
  var arrow = document.getElementById('arrow-lottie');
  if (arrow && window.lottie) {
    window.lottie.loadAnimation({ container: arrow, renderer: 'svg', loop: true, autoplay: true, path: arrow.dataset.src });
  }
})();
