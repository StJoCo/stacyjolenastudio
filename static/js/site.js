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

// Pageable boxes (testimonials): arrows, dots, and swipe via CSS scroll-snap.
(function () {
  document.querySelectorAll("[data-slider]").forEach(function (box) {
    var track = box.querySelector(".slides");
    var slides = Array.prototype.slice.call(track.children);
    var dots = box.querySelector(".slider-dots");
    var current = 0;
    function go(i) {
      current = (i + slides.length) % slides.length;
      track.scrollTo({ left: current * track.clientWidth });
      fit();
    }
    slides.forEach(function (slide, i) {
      var b = document.createElement("button");
      b.type = "button";
      b.setAttribute("aria-label", "Show " + (box.getAttribute("data-label") || "slide") + " " + (i + 1) + " of " + slides.length);
      b.addEventListener("click", function () { go(i); });
      dots.appendChild(b);
    });
    function fit() { track.style.height = slides[current].offsetHeight + "px"; }
    function mark() {
      current = Math.round(track.scrollLeft / track.clientWidth);
      fit();
      Array.prototype.forEach.call(dots.children, function (d, i) {
        d.setAttribute("aria-current", i === current ? "true" : "false");
      });
    }
    var t;
    track.addEventListener("scroll", function () { clearTimeout(t); t = setTimeout(mark, 60); });
    box.querySelector(".slider-prev").addEventListener("click", function () { go(current - 1); });
    box.querySelector(".slider-next").addEventListener("click", function () { go(current + 1); });
    box.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") go(current - 1);
      if (e.key === "ArrowRight") go(current + 1);
    });
    window.addEventListener("resize", function () { track.scrollLeft = current * track.clientWidth; fit(); });
    // Optional autoplay (data-autoplay="seconds"); pauses while hovered, focused or touched,
    // and never runs for people who ask their device to reduce motion.
    var secs = parseFloat(box.getAttribute("data-autoplay"));
    if (secs && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      var paused = false;
      ["mouseenter", "focusin", "touchstart"].forEach(function (ev) { box.addEventListener(ev, function () { paused = true; }, { passive: true }); });
      ["mouseleave", "focusout"].forEach(function (ev) { box.addEventListener(ev, function () { paused = false; }); });
      setInterval(function () { if (!paused && !document.hidden) go(current + 1); }, secs * 1000);
    }
    mark();
  });
})();
