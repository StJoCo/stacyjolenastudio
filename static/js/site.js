// Mobile menu toggle and dropdown menus. Everything works without this
// script except opening the menus by tap on small screens.
// Home page: measure everything except the slideshow (header, service
// boxes, footer) so the CSS can size the slideshow to fill what's left of
// the screen, and the whole page fits in one view.
(function () {
  var track = document.querySelector(".hero-slider .slides");
  if (!track) return;
  var root = document.documentElement;
  function measure() {
    root.style.setProperty("--home-rest", (document.body.offsetHeight - track.offsetHeight) + "px");
  }
  measure();
  window.addEventListener("resize", measure);
  // Fonts and images can change the page height once they load.
  window.addEventListener("load", function () { measure(); window.dispatchEvent(new Event("resize")); });
})();

(function () {
  var toggle = document.querySelector(".menu-toggle");
  var nav = document.getElementById("site-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }
  document.querySelectorAll(".has-sub > button").forEach(function (btn) {
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      var li = btn.parentElement;
      var open = !li.classList.contains("open");
      document.querySelectorAll(".has-sub.open").forEach(function (o) {
        o.classList.remove("open");
        o.firstElementChild.setAttribute("aria-expanded", "false");
      });
      li.classList.toggle("open", open);
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
  });
  document.addEventListener("click", function () {
    document.querySelectorAll(".has-sub.open").forEach(function (o) {
      o.classList.remove("open");
      o.firstElementChild.setAttribute("aria-expanded", "false");
    });
  });
})();

// Pageable boxes (home slideshow, testimonials): arrows, dots, swipe via CSS
// scroll-snap, and a seamless loop. A copy of the last slide sits before the
// first and a copy of the first after the last; on landing on a copy the box
// jumps (invisibly) to the real slide, so it keeps moving in one direction.
(function () {
  function cloneOf(slide) {
    var c = slide.cloneNode(true);
    c.setAttribute("aria-hidden", "true");
    c.setAttribute("inert", "");
    c.removeAttribute("aria-label");
    // Keep one main heading on the page: copies get a plain block instead.
    Array.prototype.forEach.call(c.querySelectorAll("h1"), function (h) {
      var d = document.createElement("div");
      d.className = h.className; d.innerHTML = h.innerHTML; h.replaceWith(d);
    });
    Array.prototype.forEach.call(c.querySelectorAll("img"), function (img) { img.removeAttribute("fetchpriority"); });
    return c;
  }
  document.querySelectorAll("[data-slider]").forEach(function (box) {
    var track = box.querySelector(".slides");
    var slides = Array.prototype.slice.call(track.children);
    var n = slides.length;
    var dots = box.querySelector(".slider-dots");
    var current = 0;
    var loop = n > 1;
    if (loop) {
      track.insertBefore(cloneOf(slides[n - 1]), slides[0]);
      track.appendChild(cloneOf(slides[0]));
    }
    var off = loop ? 1 : 0; // position of the real first slide in the track
    function jump(p) {
      var b = track.style.scrollBehavior;
      track.style.scrollBehavior = "auto";
      track.scrollLeft = p * track.clientWidth;
      track.style.scrollBehavior = b;
    }
    function go(i) {
      // i may be -1 or n: that scrolls onto a copy, and mark() then jumps.
      var p = loop ? i + off : (i + n) % n;
      current = (i % n + n) % n;
      track.scrollTo({ left: p * track.clientWidth });
      fit();
      paint();
    }
    slides.forEach(function (slide, i) {
      var b = document.createElement("button");
      b.type = "button";
      b.setAttribute("aria-label", "Show " + (box.getAttribute("data-label") || "slide") + " " + (i + 1) + " of " + n);
      b.addEventListener("click", function () { go(i); });
      dots.appendChild(b);
    });
    function fit() { track.style.height = slides[current].offsetHeight + "px"; }
    function paint() {
      Array.prototype.forEach.call(dots.children, function (d, i) {
        d.setAttribute("aria-current", i === current ? "true" : "false");
      });
    }
    function mark() {
      var p = Math.round(track.scrollLeft / track.clientWidth);
      if (loop && p === 0) { p = n; jump(p); }
      else if (loop && p === n + 1) { p = 1; jump(p); }
      current = p - off;
      fit();
      paint();
    }
    var t;
    track.addEventListener("scroll", function () { clearTimeout(t); t = setTimeout(mark, 80); });
    box.querySelector(".slider-prev").addEventListener("click", function () { go(current - 1); });
    box.querySelector(".slider-next").addEventListener("click", function () { go(current + 1); });
    box.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") go(current - 1);
      if (e.key === "ArrowRight") go(current + 1);
    });
    window.addEventListener("resize", function () { jump(current + off); fit(); });
    // Optional autoplay (data-autoplay="seconds"); pauses while hovered, focused or touched,
    // and never runs for people who ask their device to reduce motion.
    var secs = parseFloat(box.getAttribute("data-autoplay"));
    if (secs && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      var paused = false;
      ["mouseenter", "focusin", "touchstart"].forEach(function (ev) { box.addEventListener(ev, function () { paused = true; }, { passive: true }); });
      ["mouseleave", "focusout"].forEach(function (ev) { box.addEventListener(ev, function () { paused = false; }); });
      setInterval(function () { if (!paused && !document.hidden) go(current + 1); }, secs * 1000);
    }
    jump(off);
    mark();
  });
})();

// Testimonials: long quotes show a few lines with a Read more / Read less link.
// Without this script every quote simply shows in full.
(function () {
  document.querySelectorAll(".quote-card[data-long]").forEach(function (card) {
    var body = card.querySelector(".quote-body");
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "quote-more";
    btn.setAttribute("aria-expanded", "false");
    btn.textContent = "Read more";
    card.classList.add("clamped");
    btn.addEventListener("click", function () {
      var open = card.classList.toggle("clamped") === false;
      btn.textContent = open ? "Read less" : "Read more";
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
    body.after(btn);
  });
})();
