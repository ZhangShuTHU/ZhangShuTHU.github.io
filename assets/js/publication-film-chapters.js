const chapterNames = ["Question", "Method", "Findings", "Application"];
const format = (seconds) => `${Math.floor(seconds / 60)}:${String(Math.floor(seconds % 60)).padStart(2, "0")}`;
for (const film of document.querySelectorAll(".archive-brief")) {
  const video = film.querySelector("video");
  const row = film.querySelector("[data-film-chapters]");
  const track = video?.querySelector('track[kind="chapters"]');
  if (!track || !row) continue;
  let cues = [];
  let buttons = [];
  function update() {
    cues.forEach((cue, index) => {
      const active = cue.startTime <= video.currentTime && cue.endTime > video.currentTime;
      if (active) buttons[index].setAttribute("aria-current", "step");
      else buttons[index].removeAttribute("aria-current");
    });
  }
  track.addEventListener("load", () => {
    if (buttons.length || !track.track.cues?.length) return;
    cues = [...track.track.cues];
    buttons = cues.map((cue, index) => {
      const button = document.createElement("button");
      button.type = "button";
      button.title = cue.text;
      const time = document.createElement("span");
      time.textContent = format(cue.startTime);
      button.append(time, chapterNames[index] || cue.text);
      button.addEventListener("click", () => {
        if (video.readyState > 0) video.currentTime = cue.startTime;
        else {
          video.addEventListener("loadedmetadata", () => { video.currentTime = cue.startTime; }, { once: true });
          video.load();
        }
      });
      row.append(button);
      return button;
    });
    row.hidden = false;
    update();
  });
  film.addEventListener("toggle", () => {
    if (film.open && track.track.mode === "disabled") track.track.mode = "hidden";
    if (!film.open) video.pause();
  });
  video.addEventListener("timeupdate", update);
}
