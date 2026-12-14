document.addEventListener("DOMContentLoaded", () => {
  const nav = document.getElementById("navbar");
  const trigger = nav?.querySelector("[data-nav-toggle]");
  const panel = trigger && document.getElementById(trigger.getAttribute("aria-controls"));
  if (!nav || !trigger || !panel) return;
  nav.setAttribute("data-nav-ready", "");

  const compactLayout = () => trigger.getClientRects().length > 0;
  const dropdowns = [...panel.querySelectorAll("[data-nav-dropdown-toggle]")]
    .map((button) => {
      const item = button.closest(".dropdown");
      const menu = document.getElementById(button.getAttribute("aria-controls"));
      return item && menu ? { button, item, menu } : null;
    })
    .filter(Boolean);

  const expanded = (button) => button.getAttribute("aria-expanded") === "true";

  const setDropdown = ({ button, item, menu }, open) => {
    button.setAttribute("aria-expanded", String(open));
    item.classList.toggle("show", open);
    menu.classList.toggle("show", open);
  };

  const closeDropdowns = (except = null) => {
    dropdowns.forEach((dropdown) => {
      if (dropdown !== except && expanded(dropdown.button)) setDropdown(dropdown, false);
    });
  };

  const setPanel = (open) => {
    panel.classList.toggle("show", open);
    trigger.classList.toggle("collapsed", !open);
    trigger.setAttribute("aria-expanded", String(open));
    if (!open) closeDropdowns();
  };

  trigger.addEventListener("click", () => {
    setPanel(!expanded(trigger));
  });

  dropdowns.forEach((dropdown) => {
    dropdown.button.addEventListener("click", () => {
      closeDropdowns(dropdown);
      setDropdown(dropdown, !expanded(dropdown.button));
    });
  });

  document.addEventListener("click", ({ target }) => {
    if (!nav.contains(target)) setPanel(false);
    closeDropdowns(dropdowns.find(({ item }) => item.contains(target)));
  });

  // Tab may leave an open disclosure; close it without moving the new focus.
  nav.addEventListener("focusout", ({ relatedTarget }) => {
    if (!relatedTarget) return;
    if (!nav.contains(relatedTarget)) setPanel(false);
    closeDropdowns(dropdowns.find(({ item }) => item.contains(relatedTarget)));
  });

  nav.addEventListener("keydown", (event) => {
    if (event.key !== "Escape" || event.defaultPrevented) return;

    const dropdown = dropdowns.find(({ button, item }) => expanded(button) && item.contains(event.target));
    if (dropdown) {
      setDropdown(dropdown, false);
      dropdown.button.focus();
    } else if (compactLayout() && expanded(trigger)) {
      setPanel(false);
      trigger.focus();
    } else {
      return;
    }
    event.preventDefault();
  });

  // Clear stale mobile state when entering desktop and keep focus visible when
  // a resize hides the active keyboard target behind the collapsed mobile bar.
  let compact = compactLayout();
  window.addEventListener("resize", () => {
    const current = compactLayout();
    if (current === compact) return;
    const hadPanelFocus = panel.contains(document.activeElement);
    compact = current;
    setPanel(false);
    if (compact && hadPanelFocus) trigger.focus();
  });

  // The upstream back-to-top widget is a click-only div and uses its own
  // JavaScript scroll animator. Preserve its default behavior unless the
  // reader requests reduced motion; make either behavior keyboard operable.
  const backToTop = document.getElementById("back-to-top");
  if (backToTop) {
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
    backToTop.tabIndex = 0;
    backToTop.setAttribute("role", "button");
    backToTop.setAttribute("aria-label", "Back to top / 返回顶部");
    backToTop.addEventListener(
      "click",
      (event) => {
        if (!reduceMotion.matches) return;
        event.preventDefault();
        event.stopImmediatePropagation();
        window.scrollTo({ top: 0, behavior: "auto" });
      },
      { capture: true }
    );
    backToTop.addEventListener("keydown", (event) => {
      if (event.key !== "Enter" && event.key !== " ") return;
      event.preventDefault();
      if (event.repeat) return;
      backToTop.click();
      const firstLink = nav.querySelector(".navbar-brand a, a.navbar-brand") || (compactLayout() ? trigger : nav.querySelector("a"));
      firstLink?.focus({ preventScroll: true });
    });
  }
});
