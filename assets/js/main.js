/* ----------------------------------------------------------------------------
 * Portfolio interactions:
 *  - nav state + back-to-top visibility (no scroll listener)
 *  - mobile menu
 *  - scrollspy for nav links
 *  - resume manifest fetch for cache-busting
 *  - footer year
 * -------------------------------------------------------------------------- */
(function () {
  "use strict";

  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => Array.from(c.querySelectorAll(s));

  /* --------------------------- Scroll state -------------------------- */
  // A 1px sentinel sits at `y` in the document. When it leaves the viewport
  // through the top edge, the page is scrolled past it.
  function past(y, onChange) {
    if (!("IntersectionObserver" in window)) return;
    const sentinel = document.createElement("div");
    sentinel.setAttribute("aria-hidden", "true");
    sentinel.style.cssText = "position:absolute;left:0;width:1px;height:1px;pointer-events:none;top:" + y + "px";
    document.body.appendChild(sentinel);
    new IntersectionObserver((entries) => {
      const e = entries[entries.length - 1];
      onChange(!e.isIntersecting && e.boundingClientRect.top < 0);
    }).observe(sentinel);
  }

  const nav = $("#nav");
  if (nav) past(8, (on) => nav.classList.toggle("scrolled", on));

  const toTop = $("#to-top");
  if (toTop) {
    past(600, (on) => toTop.classList.toggle("show", on));
    toTop.addEventListener("click", () => window.scrollTo({ top: 0 }));
  }

  /* ------------------------------ Menu ------------------------------- */
  const burger = $("#burger");
  const links = $("#nav-links");
  if (burger && links) {
    burger.addEventListener("click", () => {
      const open = links.classList.toggle("open");
      burger.setAttribute("aria-expanded", String(open));
    });
    $$("a", links).forEach((a) =>
      a.addEventListener("click", () => {
        links.classList.remove("open");
        burger.setAttribute("aria-expanded", "false");
      })
    );
  }

  /* ---------------------------- Scrollspy ---------------------------- */
  // Marks the nav link of the section crossing the middle of the viewport.
  // Sections sit two abreast, so when both neighbours qualify the one that
  // comes first in reading order wins.
  const sections = $$("main section[id]");
  if ("IntersectionObserver" in window && sections.length) {
    const navLinks = $$("#nav-links a");
    const inBand = new Set();
    // A section the visitor chose from the nav keeps the highlight even while
    // its partner qualifies too; it hands over once it leaves the band.
    let chosen = null;
    let arrived = false;
    navLinks.forEach((a) => a.addEventListener("click", () => { chosen = a.hash.slice(1); arrived = false; }));
    const spy = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => (e.isIntersecting ? inBand.add(e.target.id) : inBand.delete(e.target.id)));
        if (chosen) {
          // The page may still be scrolling towards it, so only hand over
          // after the chosen section has been reached and then left.
          if (inBand.has(chosen)) arrived = true;
          else if (arrived) chosen = null;
        }
        const current = sections.find((s) => s.id === chosen) || sections.find((s) => inBand.has(s.id));
        const id = current ? "#" + current.id : null;
        navLinks.forEach((a) => a.classList.toggle("active", a.hash === id));
      },
      { rootMargin: "-45% 0px -50% 0px", threshold: 0 }
    );
    sections.forEach((s) => spy.observe(s));
  }

  /* ---------------------- Step progress rail ------------------------- */
  // On the case study with a sticky rail, the rail entry of the step crossing
  // the upper third of the viewport is marked current.
  const track = $(".vp-track");
  if (track && "IntersectionObserver" in window) {
    const steps = $$(".vp-step");
    const mark = (id) => $$("a", track).forEach((a) => a.classList.toggle("is-active", a.hash === "#" + id));
    const spy = new IntersectionObserver(
      (entries) => { entries.forEach((e) => { if (e.isIntersecting) mark(e.target.id); }); },
      { rootMargin: "-25% 0px -65% 0px", threshold: 0 }
    );
    steps.forEach((step) => spy.observe(step));
  }

  /* ----------------------- Resume manifest --------------------------- */
  const resumeLinks = $$(".js-resume-link");
  // Site-absolute path: this script runs on pages one level deep
  // (/projects/, /posts/), where a relative "assets/..." would resolve
  // to /projects/assets/... and 404.
  fetch("/assets/resume.manifest.json", { cache: "no-cache" })
    .then((r) => (r.ok ? r.json() : null))
    .then((m) => {
      if (!m) return;
      if (resumeLinks.length && m.sha) {
        resumeLinks.forEach((l) => {
          const url = new URL(l.href, location.href);
          url.searchParams.set("v", String(m.sha).slice(0, 8));
          l.href = url.toString();
        });
      }
    })
    .catch(() => {});

  /* ----------------------- Footer year ------------------------------- */
  const y = $("#year");
  if (y) y.textContent = new Date().getFullYear();
})();
