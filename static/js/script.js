// ============================================================
// Scroll-based Fade-Up Animations (Intersection Observer)
// ============================================================
function initScrollAnimations() {
  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
        }
      });
    },
    { threshold: 0.1 }
  );

  document.querySelectorAll(".js-fade-up").forEach((el) => observer.observe(el));
}

// ============================================================
// Header: transparent → frosted glass on scroll
// ============================================================
function initHeaderScroll() {
  const header = document.querySelector(".l-header");
  if (!header) return;

  function update() {
    header.classList.toggle("is-active", window.scrollY > 10);
  }

  window.addEventListener("scroll", update, { passive: true });
  update();
}

// ============================================================
// Smooth Scroll for same-page anchor links (with header offset)
// Handles both "#id" and "/#id" when already on that page.
// ============================================================
function scrollToHash(hash) {
  if (!hash || hash === "#") {
    window.scrollTo({ top: 0, behavior: "smooth" });
    return true;
  }
  const target = document.getElementById(decodeURIComponent(hash.slice(1)));
  if (!target) return false;
  const headerH = parseInt(
    getComputedStyle(document.documentElement).getPropertyValue("--header-h-sm").trim() || "64"
  );
  const top = target.getBoundingClientRect().top + window.scrollY - headerH;
  window.scrollTo({ top, behavior: "smooth" });
  return true;
}

function initSmoothScroll() {
  document.querySelectorAll('a[href*="#"]').forEach((anchor) => {
    anchor.addEventListener("click", (e) => {
      const url = new URL(anchor.href, window.location.href);
      const samePage = url.origin === window.location.origin && url.pathname === window.location.pathname;
      if (!samePage) return;
      if (scrollToHash(url.hash)) {
        e.preventDefault();
        closeMobileMenu();
      }
    });
  });
}

// ============================================================
// Mobile Hamburger Menu
// ============================================================
function closeMobileMenu() {
  const btnMenu = document.querySelector(".js-btn-menu");
  const globalNav = document.querySelector(".p-global-nav");
  if (!btnMenu || !globalNav) return;
  btnMenu.classList.remove("is-active");
  globalNav.classList.remove("is-show");
  setMenuState(false);
}

function setMenuState(open) {
  document.documentElement.classList.toggle("is-menu-open", open);
  document.querySelector(".l-header")?.classList.toggle("is-menu-open", open);
  document.querySelector(".js-btn-menu")?.setAttribute("aria-expanded", open ? "true" : "false");
}

function initMobileMenu() {
  const btnMenu = document.querySelector(".js-btn-menu");
  const globalNav = document.querySelector(".p-global-nav");
  if (!btnMenu || !globalNav) return;

  btnMenu.addEventListener("click", () => {
    const open = !globalNav.classList.contains("is-show");
    btnMenu.classList.toggle("is-active", open);
    globalNav.classList.toggle("is-show", open);
    setMenuState(open);
  });

  // close when a menu link is followed, on Escape, or when resizing back to desktop
  globalNav.querySelectorAll("a").forEach((a) => a.addEventListener("click", closeMobileMenu));
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeMobileMenu(); });
  window.matchMedia("(min-width: 769px)").addEventListener("change", (e) => { if (e.matches) closeMobileMenu(); });
}

// ============================================================
// Page Top Button
// ============================================================
function initPageTop() {
  const pageTop = document.querySelector(".js-page-top");
  if (!pageTop) return;

  window.addEventListener(
    "scroll",
    () => {
      pageTop.style.display = window.scrollY > 320 ? "block" : "none";
    },
    { passive: true }
  );
}

// ============================================================
// Publications: filter by type
// ============================================================
function initPubFilter() {
  const filter = document.querySelector(".js-pub-filter");
  if (!filter) return;
  const buttons = filter.querySelectorAll("[data-filter]");
  const years = document.querySelectorAll(".js-pub-year");

  buttons.forEach((btn) => {
    btn.addEventListener("click", () => {
      const type = btn.dataset.filter;
      buttons.forEach((b) => {
        const on = b === btn;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-pressed", on ? "true" : "false");
      });
      years.forEach((year) => {
        let visible = 0;
        year.querySelectorAll(".c-pub-item").forEach((item) => {
          const show = type === "all" || item.dataset.type === type;
          item.hidden = !show;
          if (show) visible++;
        });
        year.hidden = visible === 0;
      });
    });
  });
}

// ============================================================
// Init
// ============================================================
document.addEventListener("DOMContentLoaded", () => {
  initScrollAnimations();
  initHeaderScroll();
  initSmoothScroll();
  initMobileMenu();
  initPageTop();
  initPubFilter();
});
