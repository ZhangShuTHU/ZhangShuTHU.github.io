// Both downloads work without this enhancement. Never load a PDF until requested.
(() => {
  const preview = document.getElementById("cv-preview");
  const frame = document.getElementById("cv-pdf");
  const openInTab = document.getElementById("cv-download-link");
  const controls = Array.from(preview?.querySelectorAll("[data-cv-src]") ?? []);
  if (!preview || !frame || !openInTab || !controls.length || navigator.pdfViewerEnabled !== true || navigator.connection?.saveData) return;

  let selected = controls[0];
  const sync = () => {
    controls.forEach((control) => control.setAttribute("aria-pressed", String(control === selected)));
    const url = selected.dataset.cvSrc;
    frame.title = selected.dataset.cvTitle;
    openInTab.href = url;
    if (preview.open && frame.getAttribute("src") !== url) frame.src = url;
  };
  preview.addEventListener("toggle", sync);
  controls.forEach((control) => {
    control.addEventListener("click", () => {
      selected = control;
      sync();
    });
  });
  preview.hidden = false;
})();

// Keep 404 links useful if the optional search interface fails to load.
(() => {
  const launch = document.getElementById("utility-search");
  const search = document.querySelector("ninja-keys");
  if (!launch || !search || !window.customElements) return;
  customElements.whenDefined("ninja-keys").then(() => {
    if (typeof search.open !== "function") return;
    launch.hidden = false;
    launch.addEventListener("click", () => search.open());
  });
})();
