(() => {
  "use strict";
  const players = Array.from(document.querySelectorAll(".legal-audio"));
  for (const player of players) {
    const audio = player.querySelector("audio");
    const button = player.querySelector("[data-legal-play]");
    const status = player.querySelector("[data-legal-status]");
    if (!audio || !button || !status || typeof audio.play !== "function") continue;
    const label = player.dataset.title;
    const setLabel = (labelText) => {
      button.textContent = labelText;
      button.setAttribute("aria-label", labelText + ": " + label);
    };
    audio.hidden = true;
    button.hidden = false;
    audio.addEventListener("play", () => {
      for (const other of players) {
        const previous = other.querySelector("audio");
        if (previous && previous !== audio && !previous.paused) previous.pause();
      }
      audio.hidden = false;
      status.hidden = true;
      setLabel("Wstrzymaj dźwięk");
    });
    audio.addEventListener("pause", () => {
      setLabel(audio.ended ? "Odtwórz ponownie" : "Wznów dźwięk");
    });
    audio.addEventListener("ended", () => setLabel("Odtwórz ponownie"));
    const showError = () => {
      audio.hidden = false;
      status.hidden = false;
      setLabel("Odtwórz dźwięk");
    };
    audio.addEventListener("error", showError);
    button.addEventListener("click", () => {
      if (!audio.paused) { audio.pause(); return; }
      if (audio.ended) audio.currentTime = 0;
      status.hidden = true;
      if (!audio.hasAttribute("src")) audio.src = audio.dataset.src;
      const result = audio.play();
      if (result && typeof result.catch === "function") result.catch(error => {
        if (error.name !== "AbortError") showError();
      });
    });
  }
  window.addEventListener("hashchange", () => {
    for (const player of players) {
      const audio = player.querySelector("audio");
      if (audio && !audio.paused) audio.pause();
    }
  });
})();
