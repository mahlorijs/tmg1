/* TMG Quality Services: progressive enhancement only. The site reads fully without this file. */
(() => {
  'use strict';

  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fine = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  /* ---------- Loader (first visit per session only) ---------- */
  const loader = $('#loader');
  const hideLoader = () => loader && loader.classList.add('is-done');
  let seen = false;
  try {
    seen = sessionStorage.getItem('tmg-seen') === '1';
    sessionStorage.setItem('tmg-seen', '1');
  } catch (_) { /* storage can be blocked; show the loader normally */ }
  if (seen || reduce) {
    hideLoader();
  } else {
    window.addEventListener('load', () => setTimeout(hideLoader, 350));
    setTimeout(hideLoader, 3000);
  }

  /* ---------- Header, progress bar, parallax, back-to-top (one scroll loop) ---------- */
  const header = $('.site-header');
  const progress = $('.progress');
  const toTop = $('.to-top');
  const parallax = $$('[data-parallax]');
  let ticking = false;

  const onScroll = () => {
    const y = window.scrollY;
    const max = document.documentElement.scrollHeight - window.innerHeight;
    header.classList.toggle('is-scrolled', y > 24);
    progress.style.transform = `scaleX(${max > 0 ? (y / max).toFixed(4) : 0})`;
    toTop.classList.toggle('is-visible', y > 600);
    if (!reduce) {
      parallax.forEach((el) => {
        const speed = parseFloat(el.dataset.parallax) || 0;
        el.style.transform = `translate3d(0, ${(y * speed).toFixed(1)}px, 0)`;
      });
    }
    ticking = false;
  };
  window.addEventListener('scroll', () => {
    if (!ticking) {
      ticking = true;
      window.requestAnimationFrame(onScroll);
    }
  }, { passive: true });
  onScroll();

  toTop.addEventListener('click', () => {
    window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
  });

  /* ---------- Mobile menu ---------- */
  const toggle = $('.menu-toggle');
  const setMenu = (open) => {
    document.body.classList.toggle('menu-open', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  };
  toggle.addEventListener('click', () => setMenu(!document.body.classList.contains('menu-open')));
  $$('#site-nav a').forEach((a) => a.addEventListener('click', () => setMenu(false)));
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && document.body.classList.contains('menu-open')) {
      setMenu(false);
      toggle.focus();
    }
  });

  /* ---------- Page transitions: fade out, then navigate ---------- */
  document.addEventListener('click', (e) => {
    const a = e.target.closest('a[href]');
    if (!a || reduce) return;
    if (a.target || a.hasAttribute('download')) return;
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    const url = new URL(a.href, window.location.href);
    if (url.origin !== window.location.origin) return;
    if (url.pathname === window.location.pathname && url.hash) return; // in-page anchor
    if (url.href === window.location.href) return;
    e.preventDefault();
    document.body.classList.add('is-leaving');
    window.setTimeout(() => { window.location.href = url.href; }, 280);
  });
  window.addEventListener('pageshow', () => document.body.classList.remove('is-leaving'));

  /* ---------- Scroll-triggered reveals ---------- */
  const revealEls = $$('.reveal, .steps, .timeline');
  if ('IntersectionObserver' in window && !reduce) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (en.isIntersecting) {
          en.target.classList.add('is-visible');
          io.unobserve(en.target);
        }
      });
    }, { threshold: 0.15, rootMargin: '0px 0px -40px 0px' });
    revealEls.forEach((el) => io.observe(el));
  } else {
    revealEls.forEach((el) => el.classList.add('is-visible'));
  }

  /* ---------- Animated counters ---------- */
  const format = (n, plain) => (plain ? String(n) : n.toLocaleString('en-US'));
  const countUp = (el) => {
    const target = Number(el.dataset.count);
    const suffix = el.dataset.suffix || '';
    const plain = el.dataset.plain === '1';
    if (reduce) {
      el.textContent = format(target, plain) + suffix;
      return;
    }
    const duration = 1600;
    const start = performance.now();
    const step = (now) => {
      const p = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - p, 3);
      el.textContent = format(Math.round(target * eased), plain) + suffix;
      if (p < 1) window.requestAnimationFrame(step);
    };
    window.requestAnimationFrame(step);
  };
  const counters = $$('[data-count]');
  if (counters.length && 'IntersectionObserver' in window && !reduce) {
    const cio = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (en.isIntersecting) {
          countUp(en.target);
          cio.unobserve(en.target);
        }
      });
    }, { threshold: 0.6 });
    counters.forEach((el) => {
      el.textContent = el.dataset.plain === '1' ? '0' : '0' + (el.dataset.suffix || '');
      cio.observe(el);
    });
  }

  /* ---------- Typing effect on the hero headline ---------- */
  const typed = $('.typed');
  if (typed) {
    const full = typed.dataset.typed;
    if (reduce) {
      typed.textContent = full;
      typed.classList.add('is-done');
    } else {
      typed.textContent = '';
      let i = 0;
      const type = () => {
        i += 1;
        typed.textContent = full.slice(0, i);
        if (i < full.length) {
          window.setTimeout(type, 42 + Math.random() * 40);
        } else {
          typed.classList.add('is-done');
        }
      };
      window.setTimeout(type, 450);
    }
  }

  /* ---------- Magnetic buttons and ripple ---------- */
  $$('.btn').forEach((btn) => {
    btn.addEventListener('click', (e) => {
      if (reduce) return;
      const r = btn.getBoundingClientRect();
      const size = Math.max(r.width, r.height);
      const hasPointer = e.clientX || e.clientY;
      const x = hasPointer ? e.clientX - r.left : r.width / 2;
      const y = hasPointer ? e.clientY - r.top : r.height / 2;
      const span = document.createElement('span');
      span.className = 'ripple';
      span.style.width = span.style.height = `${size}px`;
      span.style.left = `${x - size / 2}px`;
      span.style.top = `${y - size / 2}px`;
      btn.appendChild(span);
      span.addEventListener('animationend', () => span.remove());
    });

    if (fine && !reduce && btn.classList.contains('btn--magnetic')) {
      btn.addEventListener('pointermove', (e) => {
        const r = btn.getBoundingClientRect();
        const x = (e.clientX - r.left - r.width / 2) * 0.2;
        const y = (e.clientY - r.top - r.height / 2) * 0.28;
        btn.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
      });
      btn.addEventListener('pointerleave', () => { btn.style.transform = ''; });
    }
  });

  /* ---------- Flip cards: tap and keyboard on touch and keyboard; tilt on mouse ---------- */
  $$('.flip').forEach((card) => {
    card.addEventListener('click', (e) => {
      if (e.target.closest('a') || fine) return; // desktop flips on hover
      card.classList.toggle('is-flipped');
    });
    card.addEventListener('keydown', (e) => {
      if (e.target !== card) return; // let links inside the back face work
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        card.classList.toggle('is-flipped');
      }
    });
    if (fine && !reduce) {
      card.addEventListener('pointermove', (e) => {
        const r = card.getBoundingClientRect();
        const px = (e.clientX - r.left) / r.width;
        const py = (e.clientY - r.top) / r.height;
        card.style.setProperty('--rx', `${((0.5 - py) * 8).toFixed(2)}deg`);
        card.style.setProperty('--ry', `${((px - 0.5) * 10).toFixed(2)}deg`);
      });
      card.addEventListener('pointerleave', () => {
        card.style.setProperty('--rx', '0deg');
        card.style.setProperty('--ry', '0deg');
      });
    }
  });

  /* ---------- Project highlights carousel ---------- */
  const carousel = $('[data-carousel]');
  if (carousel) {
    const track = $('.carousel__track', carousel);
    const slides = $$('.slide', carousel);
    const dots = $$('.dot', carousel);
    let index = 0;
    let timer = null;

    const show = (n) => {
      index = (n + slides.length) % slides.length;
      track.style.transform = `translateX(-${index * 100}%)`;
      slides.forEach((s, i) => s.setAttribute('aria-hidden', String(i !== index)));
      dots.forEach((d, i) => d.setAttribute('aria-selected', String(i === index)));
    };
    const stop = () => window.clearInterval(timer);
    const start = () => {
      stop();
      if (!reduce) timer = window.setInterval(() => show(index + 1), 6000);
    };

    $('[data-prev]', carousel).addEventListener('click', () => { show(index - 1); start(); });
    $('[data-next]', carousel).addEventListener('click', () => { show(index + 1); start(); });
    dots.forEach((d, i) => d.addEventListener('click', () => { show(i); start(); }));
    carousel.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowLeft') { show(index - 1); start(); }
      if (e.key === 'ArrowRight') { show(index + 1); start(); }
    });
    carousel.addEventListener('pointerenter', stop);
    carousel.addEventListener('pointerleave', start);
    carousel.addEventListener('focusin', stop);
    carousel.addEventListener('focusout', start);
    show(0);
    start();
  }

  /* ---------- Gallery filters ---------- */
  const filters = $$('[data-filter]');
  filters.forEach((btn) => {
    btn.addEventListener('click', () => {
      const key = btn.dataset.filter;
      filters.forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
      $$('.tile').forEach((tile) => {
        tile.classList.toggle('is-hidden', !(key === 'all' || tile.dataset.cat === key));
      });
    });
  });

  /* ---------- Welcome video: muted autoplay when visible, captions toggle, transcript sync ---------- */
  const video = $('#welcome-video');
  if (video) {
    const ccButton = $('#cc-toggle');
    const tracks = video.textTracks;
    if (ccButton && tracks && tracks[0]) {
      ccButton.addEventListener('click', () => {
        const on = tracks[0].mode !== 'showing';
        tracks[0].mode = on ? 'showing' : 'hidden';
        ccButton.setAttribute('aria-pressed', String(on));
      });
    }

    if (!reduce && 'IntersectionObserver' in window) {
      const vio = new IntersectionObserver(([entry]) => {
        if (entry.isIntersecting && entry.intersectionRatio >= 0.5) {
          video.muted = true;
          video.play().catch(() => { /* the browser may refuse; the controls remain available */ });
        } else {
          video.pause();
        }
      }, { threshold: [0, 0.5] });
      vio.observe(video);
    }

    const cues = $$('.transcript button');
    cues.forEach((btn) => {
      btn.addEventListener('click', () => {
        video.currentTime = Number(btn.dataset.time);
        video.play().catch(() => {});
      });
    });
    video.addEventListener('timeupdate', () => {
      let current = null;
      cues.forEach((btn) => {
        if (Number(btn.dataset.time) <= video.currentTime) current = btn;
      });
      cues.forEach((btn) => {
        const on = btn === current;
        btn.classList.toggle('is-current', on);
        if (on) btn.setAttribute('aria-current', 'true');
        else btn.removeAttribute('aria-current');
      });
    });
  }

  /* ---------- Contact form: prevent double submission ---------- */
  const form = $('.form');
  if (form) {
    form.addEventListener('submit', () => {
      const btn = $('.submit-btn', form);
      if (btn) {
        btn.disabled = true;
        btn.textContent = 'Sending…';
      }
    });
  }
})();
