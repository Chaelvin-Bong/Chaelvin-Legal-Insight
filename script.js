/* Chaelvin Legally — V2 interactions
   Theme, mobile navigation, article search, reading progress,
   table of contents, and copy actions. */

(function () {
  "use strict";

  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var root = document.documentElement;

  /* ---------- Theme ---------- */
  var themeToggle = document.getElementById("themeToggle");

  function setTheme(theme) {
    root.dataset.theme = theme;
    try {
      localStorage.setItem("cl-theme-v2", theme);
    } catch (error) {
      /* storage can be unavailable */
    }
    if (themeToggle) {
      themeToggle.setAttribute(
        "aria-label",
        theme === "dark" ? "Ganti ke tema terang" : "Ganti ke tema gelap"
      );
    }
  }

  if (themeToggle) {
    themeToggle.addEventListener("click", function () {
      setTheme(root.dataset.theme === "dark" ? "light" : "dark");
    });
    themeToggle.setAttribute(
      "aria-label",
      root.dataset.theme === "dark" ? "Ganti ke tema terang" : "Ganti ke tema gelap"
    );
  }

  /* ---------- Mobile navigation ---------- */
  var menuBtn = document.getElementById("menuBtn");
  var nav = document.getElementById("nav");

  function closeMenu() {
    if (!nav || !menuBtn) return;
    nav.classList.remove("is-open");
    menuBtn.setAttribute("aria-expanded", "false");
    menuBtn.setAttribute("aria-label", "Buka menu");
  }

  if (menuBtn && nav) {
    menuBtn.addEventListener("click", function () {
      var open = !nav.classList.contains("is-open");
      nav.classList.toggle("is-open", open);
      menuBtn.setAttribute("aria-expanded", String(open));
      menuBtn.setAttribute("aria-label", open ? "Tutup menu" : "Buka menu");
    });

    nav.addEventListener("click", function (event) {
      if (event.target.closest("a")) closeMenu();
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") closeMenu();
    });

    document.addEventListener("click", function (event) {
      if (!nav.classList.contains("is-open")) return;
      if (nav.contains(event.target) || menuBtn.contains(event.target)) return;
      closeMenu();
    });

    window.addEventListener("resize", function () {
      if (window.innerWidth > 780) closeMenu();
    });
  }

  /* ---------- Toast ---------- */
  var toast = document.getElementById("toast");
  var toastTimer = null;

  function showToast(message) {
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add("is-visible");
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(function () {
      toast.classList.remove("is-visible");
    }, 2200);
  }

  /* ---------- Copy actions ---------- */
  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var area = document.createElement("textarea");
      area.value = text;
      area.setAttribute("readonly", "");
      area.style.position = "fixed";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.select();
      try {
        document.execCommand("copy");
        resolve();
      } catch (error) {
        reject(error);
      } finally {
        document.body.removeChild(area);
      }
    });
  }

  document.querySelectorAll("[data-copy]").forEach(function (button) {
    button.addEventListener("click", function () {
      var value = button.getAttribute("data-copy") || "";
      var label = button.querySelector("span");
      var original = label ? label.textContent : "";
      copyText(value)
        .then(function () {
          showToast("Tersalin ke papan klip");
          if (label) {
            label.textContent = "Tersalin";
            window.setTimeout(function () {
              label.textContent = original;
            }, 1800);
          }
        })
        .catch(function () {
          showToast("Gagal menyalin. Salin manual dari kotak sitasi.");
        });
    });
  });

  /* ---------- Article index search ---------- */
  var index = document.getElementById("articleIndex");
  var search = document.getElementById("q");
  var chips = Array.prototype.slice.call(document.querySelectorAll(".chip[data-filter]"));
  var empty = document.getElementById("emptyState");
  var count = document.getElementById("filterCount");
  var status = document.getElementById("filterStatus");

  if (index && search) {
    var entries = Array.prototype.slice.call(index.querySelectorAll(".entry"));
    var activeFilter = "all";

    function applyFilter() {
      var query = search.value.trim().toLowerCase();
      var shown = 0;

      entries.forEach(function (item) {
        var haystack = (item.getAttribute("data-search") || "").toLowerCase();
        var category = item.getAttribute("data-category") || "";
        var matchesQuery = !query || haystack.indexOf(query) !== -1;
        var matchesCategory = activeFilter === "all" || category === activeFilter;
        var visible = matchesQuery && matchesCategory;
        item.hidden = !visible;
        if (visible) shown += 1;
      });

      if (count) count.textContent = String(shown);
      if (empty) empty.hidden = shown !== 0;
      if (status) {
        status.textContent =
          shown === 0
            ? "Tidak ada artikel yang cocok."
            : shown + " artikel ditampilkan.";
      }
    }

    search.addEventListener("input", applyFilter);

    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        activeFilter = chip.getAttribute("data-filter") || "all";
        chips.forEach(function (other) {
          var active = other === chip;
          other.classList.toggle("is-active", active);
          other.setAttribute("aria-pressed", String(active));
        });
        applyFilter();
      });
    });
  }

  /* ---------- Reading progress ---------- */
  var progressBar = document.getElementById("progressBar");
  var articleBody = document.getElementById("articleBody");

  if (progressBar && articleBody) {
    var ticking = false;

    function updateProgress() {
      var rect = articleBody.getBoundingClientRect();
      var scrollY = window.scrollY || window.pageYOffset;
      var start = rect.top + scrollY;
      var height = articleBody.offsetHeight;
      var viewport = window.innerHeight;
      var travelled = scrollY - start + viewport * 0.35;
      var ratio = travelled / Math.max(height, 1);
      ratio = Math.min(1, Math.max(0, ratio));
      progressBar.style.transform = "scaleX(" + ratio.toFixed(4) + ")";
      ticking = false;
    }

    function requestProgress() {
      if (!ticking) {
        ticking = true;
        window.requestAnimationFrame(updateProgress);
      }
    }

    window.addEventListener("scroll", requestProgress, { passive: true });
    window.addEventListener("resize", requestProgress);
    updateProgress();
  }

  /* ---------- Table of contents ---------- */
  var tocLinks = Array.prototype.slice.call(document.querySelectorAll(".toc__link"));
  var headings = tocLinks
    .map(function (link) {
      var id = (link.getAttribute("href") || "").replace(/^#/, "");
      return id ? document.getElementById(id) : null;
    })
    .filter(Boolean);

  if (tocLinks.length && headings.length && "IntersectionObserver" in window) {
    var tocObserver = new IntersectionObserver(
      function (records) {
        records.forEach(function (record) {
          if (!record.isIntersecting) return;
          var id = record.target.id;
          tocLinks.forEach(function (link) {
            link.classList.toggle(
              "is-current",
              link.getAttribute("href") === "#" + id
            );
          });
        });
      },
      { rootMargin: "-20% 0px -70% 0px", threshold: 0 }
    );
    headings.forEach(function (heading) {
      tocObserver.observe(heading);
    });
  }

  /* ---------- Back to top ---------- */
  var toTop = document.getElementById("toTop");

  if (toTop) {
    function toggleToTop() {
      toTop.classList.toggle("is-visible", window.scrollY > 640);
    }
    window.addEventListener("scroll", toggleToTop, { passive: true });
    toggleToTop();
    toTop.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: reduceMotion ? "auto" : "smooth" });
    });
  }

})();
