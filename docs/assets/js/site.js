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
    var total = slides.length;
    if (total < 2) return;
    var index = 0;
    var timer = null;
    var still = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    var show = function (next) {
      index = (next + total) % total;
      for (var i = 0; i < total; i++) {
        slides[i].classList.toggle('is-active', i === index);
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
    var prev = root.querySelector('[data-prev]');
    var next = root.querySelector('[data-next]');
    if (prev) prev.addEventListener('click', function () { show(index - 1); start(); });
    if (next) next.addEventListener('click', function () { show(index + 1); start(); });
    doc.addEventListener('visibilitychange', function () {
      if (doc.hidden) { stop(); } else { start(); }
    });
    show(0);
    start();
  });

  /* ---------- equipment showcase: one row that loops ---------- */
  Array.prototype.forEach.call(doc.querySelectorAll('[data-showcase]'), function (root) {
    var viewport = root.querySelector('[data-showcase-viewport]');
    var track = root.querySelector('[data-showcase-track]');
    if (!viewport || !track) return;
    var tiles = Array.prototype.slice.call(track.children);
    var total = tiles.length;
    if (total < 2) return;

    var still = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    var DURATION = 600;
    var step = 0;
    var pos = 0;            /* 0 .. total - 1 are the real items, total is the copy of the first */
    var target = 0;         /* the position the row is moving to */
    var timer = null;
    var settle = null;

    /* One copy on each side is enough to make the loop seamless. A copy of every
       item would triple the width of the row, and a very wide row is expensive to
       paint - the browser drops the resolution of a layer that is too large, which
       smears the pictures. The copies carry the picture as a background image, so
       the page keeps one real <img> per item and no copy holds back the load event. */
    var copyOf = function (tile) {
      var copy = tile.cloneNode(true);
      copy.setAttribute('aria-hidden', 'true');
      Array.prototype.forEach.call(copy.querySelectorAll('a'), function (link) {
        link.setAttribute('tabindex', '-1');
      });
      var img = copy.querySelector('img');
      if (img) {
        var media = doc.createElement('span');
        media.className = 'showcase-tile-media';
        media.style.backgroundImage = 'url("' + img.getAttribute('src') + '")';
        img.parentNode.replaceChild(media, img);
      }
      return copy;
    };
    track.insertBefore(copyOf(tiles[total - 1]), track.firstChild);
    track.appendChild(copyOf(tiles[0]));
    Array.prototype.forEach.call(track.querySelectorAll('img'), function (img) { img.draggable = false; });
    root.classList.add('is-enhanced');

    var measure = function () {
      var first = track.children[0];
      var second = track.children[1];
      step = first && second ? (second.offsetLeft - first.offsetLeft) : (first ? first.offsetWidth : 0);
      if (!step) step = 1;
    };
    /* position p: 0 .. total - 1 are the real items, total shows the copy of the
       first item and -1 shows the copy of the last one. */
    var offsetFor = function (p) { return -(p + 1) * step; };
    var apply = function (p, animate) {
      if (animate && !still) {
        track.style.transition = '';
        track.style.transform = 'translate3d(' + offsetFor(p) + 'px, 0, 0)';
      } else {
        track.style.transition = 'none';
        track.style.transform = 'translate3d(' + offsetFor(p) + 'px, 0, 0)';
        void track.offsetWidth;      /* flush, so the next change animates */
      }
    };
    /* step the row to the next position; several quick clicks keep counting */
    var move = function (dir) {
      if (settle) { window.clearTimeout(settle); settle = null; }
      if (target === total) { pos = 0; target = 0; apply(0, false); }        /* leave the copy for the real item */
      else if (target === -1) { pos = total - 1; target = total - 1; apply(total - 1, false); }
      var next = target + dir;
      if (next > total) next = 0;
      if (next < -1) next = total - 1;
      target = next;
      apply(target, true);
      settle = window.setTimeout(function () {
        settle = null;
        if (target === total) { pos = 0; target = 0; apply(0, false); }
        else if (target === -1) { pos = total - 1; target = total - 1; apply(total - 1, false); }
        else pos = target;
      }, DURATION + 80);
    };

    var stop = function () {
      if (timer) { window.clearInterval(timer); timer = null; }
    };
    var start = function () {
      stop();
      if (still) return;
      timer = window.setInterval(function () { move(1); }, 5000);
    };

    var prev = root.querySelector('[data-showcase-prev]');
    var next = root.querySelector('[data-showcase-next]');
    if (prev) prev.addEventListener('click', function () { move(-1); start(); });
    if (next) next.addEventListener('click', function () { move(1); start(); });
    root.addEventListener('keydown', function (event) {
      if (event.key === 'ArrowLeft') { move(-1); start(); }
      if (event.key === 'ArrowRight') { move(1); start(); }
    });
    root.addEventListener('mouseenter', stop);
    root.addEventListener('mouseleave', start);
    root.addEventListener('focusin', stop);
    root.addEventListener('focusout', start);
    doc.addEventListener('visibilitychange', function () {
      if (doc.hidden) { stop(); } else { start(); }
    });

    /* drag to browse the row, one item at a time */
    var dragging = false, moved = false, startX = 0, startOffset = 0;
    viewport.addEventListener('pointerdown', function (event) {
      if (event.pointerType === 'mouse' && event.button !== 0) return;
      dragging = true; moved = false; startX = event.clientX; startOffset = offsetFor(pos);
      if (viewport.setPointerCapture) viewport.setPointerCapture(event.pointerId);
    });
    viewport.addEventListener('pointermove', function (event) {
      if (!dragging) return;
      var delta = event.clientX - startX;
      if (Math.abs(delta) > 4) moved = true;
      var value = startOffset + delta;
      var low = offsetFor(pos + 1);
      var high = offsetFor(pos - 1);
      if (value < low) value = low;
      if (value > high) value = high;
      track.style.transition = 'none';
      track.style.transform = 'translate3d(' + value + 'px, 0, 0)';
    });
    var release = function (event) {
      if (!dragging) return;
      dragging = false;
      var delta = event.clientX - startX;
      if (delta < -step / 2) move(1);
      else if (delta > step / 2) move(-1);
      else apply(pos, true);
    };
    viewport.addEventListener('pointerup', release);
    viewport.addEventListener('pointercancel', release);
    viewport.addEventListener('click', function (event) {
      if (moved) { event.preventDefault(); moved = false; }
    }, true);
    window.addEventListener('resize', function () {
      measure();
      apply(pos, false);
    });

    measure();
    apply(pos, false);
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
