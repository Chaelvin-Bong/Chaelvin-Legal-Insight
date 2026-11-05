/* Chaelvin Legally — v2 interactions. No dependencies. */
(function () {
  "use strict";

  var root = document.documentElement;
  var $ = function (sel, ctx) { return (ctx || document).querySelector(sel); };
  var $$ = function (sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); };

  /* ---------------- Theme ---------------- */
  var themeBtn = $("#themeToggle");
  function applyTheme(theme) {
    root.dataset.theme = theme;
    try { localStorage.setItem("cl-theme", theme); } catch (e) {}
  }
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      applyTheme(root.dataset.theme === "light" ? "dark" : "light");
    });
  }

  /* ---------------- Header ---------------- */
  var header = $("#siteHeader");
  var menuBtn = $("#menuBtn");
  var nav = $("#nav");
  var lastY = window.scrollY;

  function onScrollHeader() {
    var y = window.scrollY;
    if (header) {
      header.classList.toggle("is-scrolled", y > 12);
      var menuOpen = nav && nav.classList.contains("is-open");
      if (!menuOpen) {
        if (y > 520 && y > lastY + 6) header.classList.add("is-hidden");
        if (y < lastY - 6 || y < 200) header.classList.remove("is-hidden");
      }
    }
    lastY = y;
    updateProgress();
    updateToTop();
  }

  function closeMenu() {
    if (!nav || !menuBtn) return;
    nav.classList.remove("is-open");
    menuBtn.setAttribute("aria-expanded", "false");
    menuBtn.setAttribute("aria-label", "Buka menu");
    document.body.classList.remove("no-scroll");
  }

  if (menuBtn && nav) {
    menuBtn.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
      menuBtn.setAttribute("aria-label", open ? "Tutup menu" : "Buka menu");
      document.body.classList.toggle("no-scroll", open);
    });
    $$("a", nav).forEach(function (a) { a.addEventListener("click", closeMenu); });
  }

  /* ---------------- Reading progress ---------------- */
  var progress = $("#progress span");
  function updateProgress() {
    if (!progress) return;
    var h = document.documentElement.scrollHeight - window.innerHeight;
    var p = h > 0 ? Math.min(1, Math.max(0, window.scrollY / h)) : 0;
    progress.style.transform = "scaleX(" + p + ")";
  }

  /* ---------------- Back to top ---------------- */
  var toTop = $("#toTop");
  function updateToTop() {
    if (toTop) toTop.classList.toggle("is-visible", window.scrollY > 700);
  }
  if (toTop) {
    toTop.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }

  /* ---------------- Reveal ---------------- */
  var revealEls = $$(".reveal");
  if (revealEls.length && "IntersectionObserver" in window) {
    var ro = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-in");
          ro.unobserve(entry.target);
        }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.05 });
    revealEls.forEach(function (el) { ro.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add("is-in"); });
  }

  /* ---------------- Toast ---------------- */
  var toast = $("#toast");
  var toastTimer;
  function showToast(message) {
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add("is-visible");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toast.classList.remove("is-visible"); }, 2200);
  }

  /* ---------------- Copy ---------------- */
  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand("copy"); resolve(); }
      catch (e) { reject(e); }
      document.body.removeChild(ta);
    });
  }

  $$("[data-copy]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      copyText(btn.getAttribute("data-copy")).then(function () {
        showToast("Tautan disalin.");
        var original = btn.innerHTML;
        btn.innerHTML = '<svg viewBox="0 0 24 24" class="icon" aria-hidden="true"><path d="M20 6L9 17l-5-5"/></svg>';
        setTimeout(function () { btn.innerHTML = original; }, 1400);
      }).catch(function () { showToast("Gagal menyalin. Silakan salin manual."); });
    });
  });

  /* ---------------- Article search + filter ---------------- */
  var searchInput = $("#searchInput");
  var grid = $("#articlesGrid");
  if (searchInput && grid) {
    var cards = $$(".card", grid);
    var chips = $$(".chip");
    var empty = $("#emptyState");
    var activeCat = "Semua";

    function normalize(s) {
      return (s || "").toLowerCase().replace(/\s+/g, " ").trim();
    }
    function applyFilter() {
      var q = normalize(searchInput.value);
      var shown = 0;
      cards.forEach(function (card) {
        var text = normalize(card.textContent);
        var cat = card.getAttribute("data-category") || "";
        var ok = (activeCat === "Semua" || cat === activeCat) && (!q || text.indexOf(q) !== -1);
        card.hidden = !ok;
        if (ok) shown++;
      });
      if (empty) empty.hidden = shown !== 0;
    }

    searchInput.addEventListener("input", applyFilter);
    searchInput.addEventListener("keydown", function (e) {
      if (e.key === "Escape") {
        searchInput.value = "";
        applyFilter();
      }
    });
    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        chips.forEach(function (c) { c.classList.remove("is-active"); });
        chip.classList.add("is-active");
        activeCat = chip.getAttribute("data-filter") || "Semua";
        applyFilter();
      });
    });
  }

  /* Focus search with "/" */
  document.addEventListener("keydown", function (e) {
    var tag = (document.activeElement && document.activeElement.tagName) || "";
    if (e.key === "/" && searchInput && tag !== "INPUT" && tag !== "TEXTAREA") {
      e.preventDefault();
      searchInput.focus();
    }
  });

  /* ---------------- Lightbox ---------------- */
  var lightbox = $("#lightbox");
  var lightboxImg = $("#lightboxImg");
  var lightboxCaption = $("#lightboxCaption");
  var lastFocus = null;

  function openLightbox(src, title) {
    if (!lightbox || !lightboxImg) return;
    lastFocus = document.activeElement;
    lightboxImg.src = src;
    lightboxImg.alt = title ? "Poster hukum: " + title : "Poster hukum";
    lightboxImg.hidden = false;
    if (lightboxCaption) lightboxCaption.textContent = title || "";
    lightbox.hidden = false;
    document.body.classList.add("no-scroll");
    var closeBtn = $(".lightbox-close", lightbox);
    if (closeBtn) closeBtn.focus();
  }
  function closeLightbox() {
    if (!lightbox) return;
    lightbox.hidden = true;
    if (lightboxImg) { lightboxImg.src = ""; lightboxImg.hidden = true; }
    document.body.classList.remove("no-scroll");
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  $$(".poster-card").forEach(function (card) {
    card.addEventListener("click", function () {
      openLightbox(card.getAttribute("data-full"), card.getAttribute("data-title"));
    });
  });
  if (lightbox) {
    $$("[data-close]", lightbox).forEach(function (el) {
      el.addEventListener("click", closeLightbox);
    });
  }

  /* ---------------- Video modal ---------------- */
  var videoModal = $("#videoModal");
  var videoPlayer = $("#videoPlayer");
  function openVideo(src) {
    if (!videoModal || !videoPlayer) return;
    lastFocus = document.activeElement;
    videoPlayer.src = src;
    videoModal.hidden = false;
    document.body.classList.add("no-scroll");
    videoPlayer.play().catch(function () {});
    var closeBtn = $(".lightbox-close", videoModal);
    if (closeBtn) closeBtn.focus();
  }
  function closeVideo() {
    if (!videoModal || !videoPlayer) return;
    videoPlayer.pause();
    videoPlayer.removeAttribute("src");
    videoPlayer.load();
    videoModal.hidden = true;
    document.body.classList.remove("no-scroll");
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  $$("[data-video]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      openVideo(btn.getAttribute("data-video"));
    });
  });
  if (videoModal) {
    $$("[data-close-video]", videoModal).forEach(function (el) {
      el.addEventListener("click", closeVideo);
    });
  }

  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
      if (lightbox && !lightbox.hidden) closeLightbox();
      if (videoModal && !videoModal.hidden) closeVideo();
      if (nav && nav.classList.contains("is-open")) closeMenu();
    }
  });

  /* ---------------- Table of contents ---------------- */
  var tocLinks = $$(".toc-link");
  if (tocLinks.length && "IntersectionObserver" in window) {
    var headings = tocLinks.map(function (link) {
      var id = link.getAttribute("href").slice(1);
      return document.getElementById(id);
    }).filter(Boolean);

    var byId = {};
    tocLinks.forEach(function (link) { byId[link.getAttribute("href").slice(1)] = link; });

    var current = null;
    var tocObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        if (current) current.classList.remove("is-active");
        var link = byId[entry.target.id];
        if (link) {
          link.classList.add("is-active");
          current = link;
        }
      });
    }, { rootMargin: "-18% 0px -68% 0px", threshold: 0 });

    headings.forEach(function (h) { tocObserver.observe(h); });
  }

  /* ---------------- Init ---------------- */
  window.addEventListener("scroll", onScrollHeader, { passive: true });
  window.addEventListener("resize", function () {
    if (window.innerWidth > 760) closeMenu();
    updateProgress();
  });
  onScrollHeader();
  updateToTop();
})();
