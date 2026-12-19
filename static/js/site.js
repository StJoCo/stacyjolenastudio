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
      // Snapping is switched off for a moment so iPhones accept the jump
      // instead of snapping back to the copy.
      track.style.scrollBehavior = "auto";
      track.style.scrollSnapType = "none";
      track.scrollLeft = p * track.clientWidth;
      requestAnimationFrame(function () {
        track.style.scrollSnapType = "";
        track.style.scrollBehavior = "";
      });
    }
    var moved = false; // becomes true once the slides move by hand or on their own
    ["touchstart", "click", "keydown"].forEach(function (ev) {
      box.addEventListener(ev, function () { moved = true; }, { passive: true });
    });
    function go(i) {
      moved = true;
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
      var exact = track.scrollLeft / track.clientWidth;
      var p = Math.round(exact);
      // Still gliding between two slides (a slow phone, or the finger let go
      // mid-way): look again shortly rather than jumping from a half-way spot.
      if (Math.abs(exact - p) > 0.02) { later(); return; }
      if (loop && p === 0) { p = n; jump(p); }
      else if (loop && p === n + 1) { p = 1; jump(p); }
      current = p - off;
      fit();
      paint();
    }
    // Wait until the swipe has fully settled (a finger may still be down).
    var t, touching = false;
    function later() { clearTimeout(t); t = setTimeout(function () { if (!touching) mark(); else later(); }, 120); }
    track.addEventListener("scroll", later, { passive: true });
    track.addEventListener("touchstart", function () { touching = true; }, { passive: true });
    track.addEventListener("touchend", function () { touching = false; later(); }, { passive: true });
    track.addEventListener("touchcancel", function () { touching = false; later(); }, { passive: true });
    box.querySelector(".slider-prev").addEventListener("click", function () { go(current - 1); });
    box.querySelector(".slider-next").addEventListener("click", function () { go(current + 1); });
    box.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") go(current - 1);
      if (e.key === "ArrowRight") go(current + 1);
    });
    // Phones report a "resize" whenever the address bar slides in or out while
    // scrolling the page; only a real change of width should move the slides.
    var width = track.clientWidth;
    window.addEventListener("resize", function () {
      if (track.clientWidth === width) return;
      width = track.clientWidth;
      jump(current + off); fit();
    });
    // Optional autoplay (data-autoplay="seconds"); pauses while a mouse is over it or
    // keyboard focus is in it, and for a while after anyone touches, clicks or swipes it.
    // Never runs for people who ask their device to reduce motion.
    var secs = parseFloat(box.getAttribute("data-autoplay"));
    if (secs && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      var hover = false, focus = false, touchedAt = 0;
      box.addEventListener("pointerenter", function (e) { if (e.pointerType === "mouse") hover = true; });
      box.addEventListener("pointerleave", function (e) { if (e.pointerType === "mouse") hover = false; });
      box.addEventListener("focusin", function (e) { focus = !!(e.target.matches && e.target.matches(":focus-visible")); });
      box.addEventListener("focusout", function () { focus = false; });
      // Any tap, swipe, click or key press restarts the wait, so it never moves
      // straight after someone has just picked a slide.
      ["touchstart", "touchend", "click", "keydown"].forEach(function (ev) {
        box.addEventListener(ev, function () { touchedAt = Date.now(); }, { passive: true });
      });
      setInterval(function () {
        if (hover || focus || touching || document.hidden) return;
        if (Date.now() - touchedAt < secs * 1500) return;
        go(current + 1);
      }, secs * 1000);
    }
    jump(off);
    mark();
    // Phones sometimes show the copy before the first slide (Collaborate) when the
    // page opens, reloads or is returned to. Until someone moves it, put it back on
    // the first slide once everything has loaded.
    function settle() {
      if (moved) return;
      jump(off); current = 0; fit(); paint();
    }
    requestAnimationFrame(settle);
    window.addEventListener("load", settle);
    window.addEventListener("pageshow", settle);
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
