
(() => {
  "use strict";
  const dialog = document.getElementById("kasacja-intro");
  const video = document.getElementById("kasacja-intro-video");
  if (!dialog || !video || typeof dialog.showModal !== "function") return;
  const progress = document.getElementById("kasacja-intro-progress");
  const label = document.getElementById("kasacja-intro-percent");
  let pageReady = false, clipFinished = false, closed = false, heartbeat = 0, finishing = false;
  let previousFrame = 0;
  const setProgress = (value) => {
    progress.value = value;
    label.textContent = value + "%";
  };
  const dismiss = () => {
    if (closed) return;
    closed = true;
    clearTimeout(heartbeat);
    video.pause();
    dialog.close();
  };
  const showProgress = () => {
    const videoPart = video.duration > 0 ? Math.min(1, video.currentTime / video.duration) : 0;
    setProgress(Math.min(99, (pageReady ? 60 : 20) + Math.floor(39 * videoPart)));
  };
  const finish = () => {
    if (closed || finishing || !pageReady || !clipFinished) return;
    finishing = true;
    clearTimeout(heartbeat);
    setProgress(100);
    // Reveal the already parsed page; noncritical external resources continue loading.
    setTimeout(dismiss, 120);
  };
  const armWatchdog = (milliseconds = 8500) => {
    clearTimeout(heartbeat);
    heartbeat = setTimeout(dismiss, milliseconds);
  };
  dialog.addEventListener("cancel", (event) => event.preventDefault());
  window.addEventListener("pagehide", dismiss, { once: true });
  video.addEventListener("error", dismiss, { once: true });
  video.addEventListener("ended", () => {
    clipFinished = true;
    armWatchdog();
    finish();
  }, { once: true });
  video.addEventListener("timeupdate", () => {
    if (!closed && !clipFinished && video.currentTime > previousFrame) {
      previousFrame = video.currentTime;
      showProgress();
      armWatchdog();
    }
  });
  const pageLoaded = () => {
    pageReady = true;
    showProgress();
    finish();
  };
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", pageLoaded, { once: true });
    showProgress();
  } else pageLoaded();
  dialog.showModal();
  armWatchdog();
  video.src = video.dataset.src;
  const play = async () => {
    try {
      await video.play();
    } catch (error) {
      if (closed) return;
      if (error.name !== "NotAllowedError") { dismiss(); return; }
      // A fresh tab generally cannot autoplay audible video. Keep the intro but respect that policy.
      video.muted = true;
      try { await video.play(); } catch { dismiss(); }
    }
  };
  void play();
})();
