import { highlightSearchTerm } from "./highlight-search-term.js";

const archive = document.querySelector(".faculty-archive");

if (archive) {
  const root = archive.querySelector("#publication-results");
  const toolbar = archive.querySelector("[data-publications-toolbar]");
  const filter = toolbar.querySelector("#bibsearch");
  const status = toolbar.querySelector("[data-publications-status]");
  const empty = archive.querySelector("[data-publications-empty]");
  const sections = archive.querySelector("[data-publications-sections]");
  const clearButtons = [...archive.querySelectorAll("[data-publications-clear]")];
  const selector = "#publication-results .bibliography > li";
  const indexFields =
    ".abbr abbr, .title, .author, .periodical, .archive-disclosure--abstract, .archive-disclosure--cite code, .archive-disclosure--highlights";
  const rows = [...root.querySelectorAll(".bibliography > li")];
  const groups = [...root.querySelectorAll("ol.bibliography")].map((list) => ({
    list,
    rows: [...list.querySelectorAll(":scope > li")],
    heading: list.previousElementSibling?.matches("h2.bibliography, h3.bibliography") ? list.previousElementSibling : null,
  }));
  const safelyDecode = (value) => {
    try {
      return decodeURIComponent(value);
    } catch {
      return value;
    }
  };

  const updateResults = () => {
    const query = filter.value.trim().toLowerCase();
    if (window.CSS?.highlights && typeof Highlight === "function") {
      highlightSearchTerm({ search: query, selector: `${selector} :is(${indexFields})`, customHighlightName: "publication-query" });
    }

    let count = 0;
    for (const row of rows) {
      row.hidden = !!query && ![...row.querySelectorAll(indexFields)].some((field) => field.textContent.toLowerCase().includes(query));
      if (!row.hidden) count++;
    }
    for (const group of groups) {
      group.list.hidden = group.rows.every((row) => row.hidden);
      if (group.heading) group.heading.hidden = group.list.hidden;
    }
    root.hidden = count === 0;
    empty.hidden = count > 0;
    if (sections) sections.hidden = !!query;
    status.textContent = query ? `${count} of ${rows.length} publications` : `${rows.length} ${rows.length === 1 ? "publication" : "publications"}`;
    clearButtons[0].disabled = !filter.value;
  };

  const readHash = () => {
    const hash = safelyDecode(location.hash.slice(1));
    const anchor = hash && document.getElementById(hash);
    filter.value = anchor ? "" : hash;
    updateResults();
  };

  // Keep native disclosures for readers without JS. With JS, put both controls
  // beside Abstract and Cite, leaving the media in its original reading order.
  for (const row of rows) {
    const actions = row.querySelector(".archive-actions");
    if (!actions) continue;
    for (const [selector, kind, label] of [
      ["[data-archive-graphic]", "figure", "Figure"],
      [".archive-brief", "film", "Film"],
    ]) {
      const detail = row.querySelector(selector);
      if (!detail) continue;
      const summary = detail.querySelector("summary");
      const button = document.createElement("button");
      detail.id = `${actions.closest("[id]").id}-media-${kind}`;
      button.type = "button";
      button.className = "archive-action academic-interactive";
      button.textContent = label;
      button.setAttribute("aria-controls", detail.id);
      button.setAttribute("aria-label", `${label} · ${summary.textContent.trim()}`);
      const mark = summary.querySelector(".film-play-mark")?.cloneNode(true);
      if (mark) button.prepend(mark);
      else {
        const chevron = document.createElement("span");
        chevron.className = "archive-action__chevron";
        button.append(chevron);
      }
      const sync = () => button.setAttribute("aria-expanded", String(detail.open));
      button.addEventListener("click", () => {
        detail.open = !detail.open;
        sync();
      });
      detail.addEventListener("toggle", sync);
      sync();
      actions.append(button);
      summary.hidden = true;
    }
  }

  const compact = toolbar.querySelector("[data-archive-compact]");
  const graphics = [...root.querySelectorAll("[data-archive-graphic]")];
  if (compact && graphics.length) {
    const syncCompact = () => {
      const closed = graphics.every((detail) => !detail.open);
      compact.setAttribute("aria-pressed", String(closed));
      compact.textContent = closed ? "Expand figures" : "Compact list";
      root.classList.toggle("archive-results--compact", closed);
    };
    syncCompact();
    compact.hidden = false;
    compact.addEventListener("click", () => {
      const open = graphics.every((detail) => !detail.open);
      graphics.forEach((detail) => {
        detail.open = open;
      });
      syncCompact();
    });
    graphics.forEach((detail) => detail.addEventListener("toggle", syncCompact));
  }

  for (const detail of root.querySelectorAll(".archive-brief")) {
    const video = detail.querySelector("video");
    let opened = false;
    detail.addEventListener("toggle", () => {
      if (!detail.open) {
        video?.pause();
        return;
      }
      if (!opened && video?.textTracks[0]) {
        video.textTracks[0].mode = "showing";
        opened = true;
      }
      for (const other of root.querySelectorAll(".archive-brief[open]")) {
        if (other !== detail) other.open = false;
      }
    });
  }

  const figureDialog = archive.querySelector("#publication-figure-dialog");
  if (figureDialog && typeof figureDialog.showModal === "function") {
    const viewport = figureDialog.querySelector(".review-dialog__viewport");
    const caption = figureDialog.querySelector(".review-dialog__caption");
    const heading = figureDialog.querySelector("h2");
    const zoom = figureDialog.querySelector("[data-review-zoom-level]");
    const scales = [1, 1.5, 2, 2.5, 3];
    let current = 0;
    let trigger;
    const zoomOut = figureDialog.querySelector('[data-review-scale="-1"]');
    const zoomIn = figureDialog.querySelector('[data-review-scale="1"]');
    const applyZoom = (idx) => {
      current = Math.min(scales.length - 1, Math.max(0, idx));
      const plate = viewport.firstElementChild;
      if (!plate) return;
      plate.style.width = `${scales[current] * 100}%`;
      zoom.textContent = `${Math.round(100 * scales[current])}%`;
      zoomOut.disabled = current === 0;
      zoomIn.disabled = current === scales.length - 1;
      if (current === 0) viewport.scrollLeft = 0;
    };
    for (const original of root.querySelectorAll(".review-figure__original")) {
      const figure = original.closest("figure");
      const plate = original.querySelector(".review-plate");
      if (!plate) continue;
      const title = figure.querySelector(".research-graphic__title").textContent.trim();
      const button = document.createElement("button");
      button.type = "button";
      button.className = "review-figure__trigger";
      button.setAttribute("aria-haspopup", "dialog");
      button.setAttribute("aria-label", `View graphical abstract: ${title}`);
      plate.before(button);
      button.append(plate);
      button.addEventListener("click", () => {
        trigger = button;
        heading.textContent = title;
        caption.textContent = Array.from(figure.querySelector("figcaption").children, (el) => el.textContent.trim()).join(" · ");
        viewport.replaceChildren(plate.cloneNode(true));
        figureDialog.showModal();
        applyZoom(window.matchMedia("(max-width: 540px)").matches ? 2 : 0);
        viewport.scrollLeft = 0;
        viewport.scrollTop = 0;
        figureDialog.querySelector("[data-review-close]").focus();
      });
    }
    zoomIn.addEventListener("click", () => applyZoom(current + 1));
    zoomOut.addEventListener("click", () => applyZoom(current - 1));
    figureDialog.querySelector("[data-review-close]").addEventListener("click", () => figureDialog.close());
    figureDialog.addEventListener("close", () => {
      viewport.replaceChildren();
      trigger?.focus();
    });
  }

  let pendingFilter;
  filter.addEventListener("input", () => {
    clearTimeout(pendingFilter);
    clearButtons[0].disabled = !filter.value;
    pendingFilter = setTimeout(updateResults, 300);
  });
  for (const button of clearButtons) {
    button.addEventListener("click", () => {
      clearTimeout(pendingFilter);
      filter.focus();
      filter.value = "";
      if (location.hash) history.replaceState(history.state, "", location.pathname + location.search);
      updateResults();
    });
  }
  window.addEventListener("hashchange", () => {
    clearTimeout(pendingFilter);
    readHash();
  });
  filter.closest(".archive-filter").hidden = false;
  status.hidden = false;
  readHash();

  for (const trigger of root.querySelectorAll(".publication-author-note")) {
    const note = document.getElementById(trigger.getAttribute("aria-describedby"));
    if (note) {
      // Preserve structured line breaks through HTML minification. The theme renders this as plain text.
      trigger.dataset.content = Array.from(note.childNodes, (node) => (node.nodeName === "BR" ? "\n" : node.textContent)).join("");
    }
    let afterTap;
    trigger.addEventListener("click", () => {
      trigger.focus({ preventScroll: true });
      cancelAnimationFrame(afterTap);
      // Touch can emit a mouseleave after focus. Reuse the theme's focus handler once the tap settles.
      afterTap = requestAnimationFrame(() => {
        if (document.activeElement !== trigger) return;
        const bubble = document.querySelector(".af-popover");
        if (!bubble || bubble.hidden) trigger.dispatchEvent(new Event("focus"));
      });
    });
    trigger.addEventListener("keydown", (event) => {
      if (event.key !== "Escape") return;
      cancelAnimationFrame(afterTap);
      const bubble = document.querySelector(".af-popover:not([hidden])");
      if (bubble?.textContent === trigger.dataset.content) {
        bubble.hidden = true;
        event.preventDefault();
      }
    });
  }

  const close = (button, panel) => {
    button.setAttribute("aria-expanded", "false");
    panel.hidden = true;
  };

  for (const button of root.querySelectorAll("[data-publication-panel]")) {
    const panel = document.getElementById(button.getAttribute("aria-controls"));
    if (!panel) continue;
    button.hidden = false;
    button.addEventListener("click", () => {
      if (!panel.hidden) {
        close(button, panel);
        return;
      }
      for (const other of button.closest(".archive-actions").querySelectorAll('[data-publication-panel][aria-expanded="true"]')) {
        const previousPanel = document.getElementById(other.getAttribute("aria-controls"));
        if (previousPanel) close(other, previousPanel);
      }
      button.setAttribute("aria-expanded", "true");
      panel.hidden = false;
    });
    const closeOnEscape = (event) => {
      if (event.key !== "Escape" || event.defaultPrevented || panel.hidden) return;
      event.preventDefault();
      close(button, panel);
      button.focus();
    };
    button.addEventListener("keydown", closeOnEscape);
    panel.addEventListener("keydown", closeOnEscape);
  }

  for (const button of root.querySelectorAll("[data-publication-copy]")) {
    const panel = button.closest(".archive-disclosure");
    const code = panel.querySelector("code");
    const copyStatus = panel.querySelector("[data-publication-copy-status]");
    if (!code) continue;
    button.hidden = false;
    button.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(code.innerText.trim());
        copyStatus.textContent = "BibTeX copied.";
      } catch {
        const selection = window.getSelection();
        if (selection) {
          const range = document.createRange();
          range.selectNodeContents(code);
          selection.removeAllRanges();
          selection.addRange(range);
        }
        copyStatus.textContent = "BibTeX selected. Copy it with your device’s copy shortcut.";
      }
    });
  }
}
