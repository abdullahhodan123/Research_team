/* Dawn of Bioinformatics — main.js (vanilla JS, no dependencies)
   1. Sticky navbar: transparent over the hero, solid navy on scroll.
   2. Animated DNA / particle network canvas in the hero.
   3. Animated stat counters (IntersectionObserver, once).
   4. Scroll-reveal animations.
   5. Testimonials slider (prev / next, auto-advance).
   6. Mobile nav toggle.
*/
(function () {
  "use strict";

  /* --- 1. Navbar --- */
  var navbar = document.getElementById("navbar");
  var onScroll = function () {
    if (navbar) navbar.classList.toggle("scrolled", window.scrollY > 40);
  };
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* --- 6. Mobile nav toggle --- */
  var toggle = document.getElementById("navToggle");
  var menu = document.getElementById("navMenu");
  if (toggle && menu) {
    toggle.addEventListener("click", function () {
      var open = menu.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(open));
      if (!open) {
        menu.querySelectorAll(".nav-drop.open").forEach(function (d) {
          d.classList.remove("open");
          var b = d.querySelector(".nav-drop__btn");
          if (b) b.setAttribute("aria-expanded", "false");
        });
      }
    });
  }

  /* --- 6b. Navbar dropdown toggles (click / keyboard) --- */
  var drops = document.querySelectorAll(".nav-drop");
  drops.forEach(function (drop) {
    var btn = drop.querySelector(".nav-drop__btn");
    if (!btn) return;
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      var willOpen = !drop.classList.contains("open");
      drops.forEach(function (d) {
        d.classList.remove("open");
        var b = d.querySelector(".nav-drop__btn");
        if (b) b.setAttribute("aria-expanded", "false");
      });
      if (willOpen) {
        drop.classList.add("open");
        btn.setAttribute("aria-expanded", "true");
      }
    });
  });
  document.addEventListener("click", function (e) {
    if (!e.target.closest(".nav-drop")) {
      drops.forEach(function (d) {
        d.classList.remove("open");
        var b = d.querySelector(".nav-drop__btn");
        if (b) b.setAttribute("aria-expanded", "false");
      });
    }
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
      drops.forEach(function (d) {
        d.classList.remove("open");
        var b = d.querySelector(".nav-drop__btn");
        if (b) b.setAttribute("aria-expanded", "false");
      });
    }
  });

  /* --- 2. DNA / particle network canvas --- */
  var canvas = document.getElementById("dnaCanvas");
  if (canvas) {
    var ctx = canvas.getContext("2d");
    var particles = [];
    var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var resize = function () {
      canvas.width = canvas.offsetWidth;
      canvas.height = canvas.offsetHeight;
    };
    resize();
    window.addEventListener("resize", resize);
    var COUNT = 55;
    for (var i = 0; i < COUNT; i++) {
      particles.push({
        x: Math.random(), y: Math.random(),
        vx: (Math.random() - 0.5) * 0.0006,
        vy: (Math.random() - 0.5) * 0.0006,
        r: 1.5 + Math.random() * 2.5,
      });
    }
    var draw = function () {
      var w = canvas.width, h = canvas.height;
      ctx.clearRect(0, 0, w, h);
      // Double-helix sine waves (the "DNA" accent).
      ctx.strokeStyle = "rgba(45,212,167,0.35)";
      ctx.lineWidth = 2;
      for (var s = 0; s < 2; s++) {
        ctx.beginPath();
        for (var x = 0; x <= w; x += 8) {
          var y = h * 0.5 + Math.sin(x / 90 + (s ? Math.PI : 0) + performance.now() / 2400) * h * 0.22;
          if (x === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
      // Particle network.
      particles.forEach(function (p) {
        p.x += p.vx; p.y += p.vy;
        if (p.x < 0 || p.x > 1) p.vx *= -1;
        if (p.y < 0 || p.y > 1) p.vy *= -1;
        ctx.beginPath();
        ctx.arc(p.x * w, p.y * h, p.r, 0, Math.PI * 2);
        ctx.fillStyle = "rgba(45,212,167,0.8)";
        ctx.fill();
      });
      for (var a = 0; a < particles.length; a++) {
        for (var b = a + 1; b < particles.length; b++) {
          var dx = (particles[a].x - particles[b].x) * w;
          var dy = (particles[a].y - particles[b].y) * h;
          var dist = Math.sqrt(dx * dx + dy * dy);
          if (dist < 130) {
            ctx.beginPath();
            ctx.moveTo(particles[a].x * w, particles[a].y * h);
            ctx.lineTo(particles[b].x * w, particles[b].y * h);
            ctx.strokeStyle = "rgba(45,212,167," + (0.18 * (1 - dist / 130)) + ")";
            ctx.lineWidth = 1;
            ctx.stroke();
          }
        }
      }
      if (!reduced) requestAnimationFrame(draw);
    };
    draw();
  }

  /* --- 3. Animated stat counters --- */
  var counters = document.querySelectorAll(".counter");
  var animateCounter = function (el) {
    var target = parseInt(el.getAttribute("data-target"), 10) || 0;
    var start = null, DURATION = 1400;
    var step = function (ts) {
      if (!start) start = ts;
      var p = Math.min((ts - start) / DURATION, 1);
      el.textContent = Math.round(target * (1 - Math.pow(1 - p, 3))).toLocaleString();
      if (p < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  };
  if ("IntersectionObserver" in window) {
    var counterObs = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { animateCounter(e.target); counterObs.unobserve(e.target); }
      });
    }, { threshold: 0.5 });
    counters.forEach(function (c) { counterObs.observe(c); });
  } else {
    counters.forEach(function (c) { c.textContent = c.getAttribute("data-target"); });
  }

  /* --- 4. Scroll reveal --- */
  var revealEls = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var revObs = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("visible"); revObs.unobserve(e.target); }
      });
    }, { threshold: 0.12 });
    revealEls.forEach(function (el) { revObs.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add("visible"); });
  }

  /* --- 5. Testimonials slider --- */
  var slider = document.getElementById("testimonialSlider");
  if (slider) {
    var slides = slider.querySelectorAll(".testimonial");
    var idx = 0;
    var show = function (n) {
      idx = (n + slides.length) % slides.length;
      slides.forEach(function (s, i) { s.classList.toggle("active", i === idx); });
    };
    var prev = document.getElementById("sliderPrev");
    var next = document.getElementById("sliderNext");
    if (prev) prev.addEventListener("click", function () { show(idx - 1); });
    if (next) next.addEventListener("click", function () { show(idx + 1); });
    if (slides.length > 1) setInterval(function () { show(idx + 1); }, 6000);
  }
})();
