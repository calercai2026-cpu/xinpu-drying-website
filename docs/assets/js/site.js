/* Xinpu Drying - progressive enhancement
   header state, mobile navigation, hero carousel, about media carousel, product
   gallery, inquiry form.
   Every feature degrades gracefully: without JavaScript the navigation, hero and
   gallery still work through CSS, and the inquiry form falls back to a mailto link. */
(function () {
  'use strict';
  var doc = document;

  /* ---------- header: becomes fixed once the overlay header leaves the hero ---------- */
  var header = doc.querySelector('[data-header]');
  if (header && header.classList.contains('header--overlay')) {
    var syncHeader = function () {
      header.classList.toggle('is-scrolled', window.pageYOffset > 48);
    };
    syncHeader();
    window.addEventListener('scroll', syncHeader, { passive: true });
  }

  /* ---------- mobile navigation ---------- */
  var toggle = doc.querySelector('.nav-toggle');
  var nav = doc.getElementById('site-nav');
  var setNav = function (open) {
    if (!toggle || !nav) return;
    toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    nav.classList.toggle('is-open', open);
  };
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      setNav(toggle.getAttribute('aria-expanded') !== 'true');
    });
    nav.addEventListener('click', function (event) {
      if (event.target.closest('a')) setNav(false);
    });
    doc.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
        setNav(false);
        toggle.focus();
      }
    });
    window.addEventListener('resize', function () {
      if (window.innerWidth > 960) setNav(false);
    });
  }

  var subToggles = doc.querySelectorAll('.sub-toggle');
  Array.prototype.forEach.call(subToggles, function (button) {
    button.addEventListener('click', function () {
      var open = button.getAttribute('aria-expanded') !== 'true';
      Array.prototype.forEach.call(subToggles, function (other) {
        other.setAttribute('aria-expanded', other === button && open ? 'true' : 'false');
      });
    });
  });

  /* ---------- hero carousel ---------- */
  var hero = doc.querySelector('[data-hero]');
  if (hero) {
    var slides = hero.querySelectorAll('.hero-slide');
    var captions = hero.querySelectorAll('.hero-caption');
    var dots = hero.querySelectorAll('.hero-dot');
    var counter = hero.querySelector('[data-current]');
    var total = slides.length;
    var index = 0;
    var timer = null;
    var reduceMotion = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    var pad = function (value) { return (value < 10 ? '0' : '') + value; };
    var show = function (next) {
      index = (next + total) % total;
      for (var i = 0; i < total; i++) {
        slides[i].classList.toggle('is-active', i === index);
        if (captions[i]) captions[i].classList.toggle('is-active', i === index);
        if (dots[i]) {
          dots[i].classList.toggle('is-active', i === index);
          dots[i].setAttribute('aria-current', i === index ? 'true' : 'false');
        }
      }
      if (counter) counter.textContent = pad(index + 1);
    };
    var stop = function () {
      if (timer) { window.clearInterval(timer); timer = null; }
    };
    var start = function () {
      stop();
      if (reduceMotion || total < 2) return;
      timer = window.setInterval(function () { show(index + 1); }, 6000);
    };
    var prev = hero.querySelector('[data-prev]');
    var next = hero.querySelector('[data-next]');
    if (prev) prev.addEventListener('click', function () { show(index - 1); start(); });
    if (next) next.addEventListener('click', function () { show(index + 1); start(); });
    Array.prototype.forEach.call(dots, function (dot) {
      dot.addEventListener('click', function () {
        show(parseInt(dot.getAttribute('data-goto'), 10) || 0);
        start();
      });
    });
    hero.addEventListener('mouseenter', stop);
    hero.addEventListener('mouseleave', start);
    hero.addEventListener('focusin', stop);
    hero.addEventListener('focusout', start);
    doc.addEventListener('visibilitychange', function () {
      if (doc.hidden) { stop(); } else { start(); }
    });
    show(0);
    start();
  }

  /* ---------- compact media carousel (home about section) ---------- */
  Array.prototype.forEach.call(doc.querySelectorAll('[data-carousel]'), function (root) {
    var slides = root.querySelectorAll('.about-slide');
    var dots = root.querySelectorAll('.about-dot');
    var total = slides.length;
    if (total < 2) return;
    var index = 0;
    var timer = null;
    var still = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    var show = function (next) {
      index = (next + total) % total;
      for (var i = 0; i < total; i++) {
        slides[i].classList.toggle('is-active', i === index);
        if (dots[i]) {
          dots[i].classList.toggle('is-active', i === index);
          dots[i].setAttribute('aria-current', i === index ? 'true' : 'false');
        }
      }
    };
    var stop = function () {
      if (timer) { window.clearInterval(timer); timer = null; }
    };
    var start = function () {
      stop();
      if (still) return;
      timer = window.setInterval(function () { show(index + 1); }, 5000);
    };
    Array.prototype.forEach.call(dots, function (dot) {
      dot.addEventListener('click', function () {
        show(parseInt(dot.getAttribute('data-goto'), 10) || 0);
        start();
      });
    });
    root.addEventListener('mouseenter', stop);
    root.addEventListener('mouseleave', start);
    root.addEventListener('focusin', stop);
    root.addEventListener('focusout', start);
    doc.addEventListener('visibilitychange', function () {
      if (doc.hidden) { stop(); } else { start(); }
    });
    show(0);
    start();
  });

  /* ---------- product gallery ---------- */
  var gallery = doc.querySelector('[data-gallery]');
  if (gallery) {
    var mainImage = gallery.querySelector('.gallery-main img');
    var thumbs = gallery.querySelectorAll('.gallery-thumb');
    Array.prototype.forEach.call(thumbs, function (thumb) {
      thumb.addEventListener('click', function () {
        if (!mainImage) return;
        mainImage.src = thumb.getAttribute('data-src');
        mainImage.alt = thumb.getAttribute('data-alt') || '';
        var w = parseInt(thumb.getAttribute('data-w'), 10);
        var h = parseInt(thumb.getAttribute('data-h'), 10);
        if (w && h) {
          mainImage.setAttribute('width', w);
          mainImage.setAttribute('height', h);
        }
        Array.prototype.forEach.call(thumbs, function (other) {
          other.classList.toggle('is-active', other === thumb);
        });
      });
    });
  }

  /* ---------- inquiry form: pre-fill the equipment and open a pre-addressed email ---------- */
  var form = doc.querySelector('[data-inquiry]');
  if (form) {
    var to = form.getAttribute('data-to');
    var status = form.querySelector('[data-status]');
    var productField = form.querySelector('[name="product"]');
    var mapNode = doc.getElementById('product-map');
    var productMap = {};
    if (mapNode) {
      try { productMap = JSON.parse(mapNode.textContent); } catch (error) { productMap = {}; }
    }
    var wanted = new URLSearchParams(window.location.search).get('product');
    if (wanted && productField && !productField.value) {
      productField.value = productMap[wanted] || wanted.replace(/-/g, ' ');
    }
    form.addEventListener('submit', function (event) {
      event.preventDefault();
      if (typeof form.reportValidity === 'function' && !form.reportValidity()) return;
      var data = new FormData(form);
      var value = function (key) { return String(data.get(key) || '').trim(); };
      var name = value('name');
      var company = value('company');
      var product = value('product');
      var lines = [
        'Name: ' + name,
        'Company: ' + (company || '-'),
        'Email: ' + value('email'),
        'Phone / WhatsApp: ' + (value('phone') || '-'),
        'Equipment: ' + (product || '-'),
        '',
        'Material, capacity and requirements:',
        value('message')
      ];
      var subject = 'Inquiry' + (product ? ': ' + product : '') + ' - ' + (company || name);
      window.location.href = 'mailto:' + to + '?subject=' + encodeURIComponent(subject) +
        '&body=' + encodeURIComponent(lines.join('\n'));
      if (status) {
        status.textContent = 'Your email program should now open with the inquiry pre-filled. ' +
          'If it does not, please send the same details to ' + to + '.';
      }
    });
  }
})();
