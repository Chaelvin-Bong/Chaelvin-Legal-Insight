/* Chaelvin Legally — small, quiet interactions. No dependencies. */
(function () {
  "use strict";

  var root = document.documentElement;
  var $ = function (sel, ctx) { return (ctx || document).querySelector(sel); };
  var $$ = function (sel, ctx) {
    return Array.prototype.slice.call((ctx || document).querySelectorAll(sel));
  };

  /* ---------------- Theme ---------------- */
  var themeBtn = $("#themeToggle");
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var next = root.dataset.theme === "light" ? "dark" : "light";
      root.dataset.theme = next;
      try { localStorage.setItem("cl-theme", next); } catch (e) {}
    });
  }

  /* ---------------- Mobile menu ---------------- */
  var menuBtn = $("#menuBtn");
  var nav = $("#nav");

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
    $$("a", nav).forEach(function (link) {
      link.addEventListener("click", closeMenu);
    });
  }

  /* ---------------- Header hairline + progress + back to top ---------------- */
  var header = $("#siteHeader");
  var progress = $("#progress span");
  var toTop = $("#toTop");

  function onScroll() {
    if (header) header.classList.toggle("is-scrolled", window.scrollY > 8);
    if (progress) {
      var max = document.documentElement.scrollHeight - window.innerHeight;
      var ratio = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
      progress.style.transform = "scaleX(" + ratio + ")";
    }
    if (toTop) toTop.classList.toggle("is-visible", window.scrollY > 640);
  }

  if (toTop) {
    toTop.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }

  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", function () {
    if (window.innerWidth > 760) closeMenu();
    onScroll();
  });
  onScroll();

  /* ---------------- Toast ---------------- */
  var toast = $("#toast");
  var toastTimer;
  function showToast(message) {
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add("is-visible");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () {
      toast.classList.remove("is-visible");
    }, 2200);
  }

  /* ---------------- Copy link / citation ---------------- */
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
      try {
        document.execCommand("copy");
        resolve();
      } catch (e) {
        reject(e);
      }
      document.body.removeChild(ta);
    });
  }

  $$("[data-copy]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      copyText(btn.getAttribute("data-copy"))
        .then(function () {
          var isCitation = btn.classList.contains("btn-small");
          showToast(isCitation ? "Sitasi disalin." : "Tautan disalin.");
          var original = btn.innerHTML;
          if (isCitation) {
            btn.textContent = "Tersalin";
          } else {
            btn.innerHTML =
              '<svg viewBox="0 0 24 24" class="icon" aria-hidden="true"><path d="M20 6L9 17l-5-5"/></svg>';
          }
          setTimeout(function () {
            btn.innerHTML = original;
          }, 1600);
        })
        .catch(function () {
          showToast("Gagal menyalin. Silakan salin manual.");
        });
    });
  });

  /* ---------------- Table of contents ---------------- */
  var tocLinks = $$(".toc-link");
  if (tocLinks.length) {
    var byId = {};
    tocLinks.forEach(function (link) {
      var id = link.getAttribute("href").slice(1);
      (byId[id] = byId[id] || []).push(link);
    });

    var headings = Object.keys(byId)
      .map(function (id) { return document.getElementById(id); })
      .filter(Boolean);

    function setActive(id) {
      tocLinks.forEach(function (link) { link.classList.remove("is-active"); });
      (byId[id] || []).forEach(function (link) { link.classList.add("is-active"); });
    }

    if (headings.length && "IntersectionObserver" in window) {
      var current = null;
      var observer = new IntersectionObserver(
        function (entries) {
          entries.forEach(function (entry) {
            if (!entry.isIntersecting) return;
            if (current === entry.target.id) return;
            current = entry.target.id;
            setActive(current);
          });
        },
        { rootMargin: "-16% 0px -70% 0px", threshold: 0 }
      );
      headings.forEach(function (h) { observer.observe(h); });
    }

    $$(".toc-mobile a", document).forEach(function (link) {
      link.addEventListener("click", function () {
        var box = link.closest("details");
        if (box) box.removeAttribute("open");
      });
    });
  }

  /* ---------------- Escape ---------------- */
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && nav && nav.classList.contains("is-open")) {
      closeMenu();
      if (menuBtn) menuBtn.focus();
    }
  });
})();
