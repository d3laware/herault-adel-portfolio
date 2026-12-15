const largeUrl = (file) => "images/large/" + encodeURIComponent(file);

// ---------- Galerie ----------
const grid = document.getElementById("grid");
const viewer = document.getElementById("viewer");

// Ordre d'affichage des catégories.
const CATEGORIES = [
  ["creteil", "Créteil – Chambly", "Nationale 1 — US Créteil · Chambly FC — 12.12.2026"],
  ["u18", "U18 R1", "13.12.2026"],
  ["sport", "Sport"],
  ["portrait", "Portraits"],
  ["videos", "Vidéos"],
  ["paysage", "Paysages"],
  ["architecture", "Architecture"],
  ["rue", "Street"],
];
const rank = (key) => CATEGORIES.findIndex(([k]) => k === key);

if (grid) {
  const lazyObserver = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        const img = entry.target;
        img.src = img.dataset.src;
        img.decode().catch(() => {}).then(() => img.classList.add("loaded"));
        lazyObserver.unobserve(img);
      }
    },
    { rootMargin: "1000px" }
  );

  PHOTOS.sort((a, b) => rank(a.category) - rank(b.category));

  PHOTOS.forEach((photo, i) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.setAttribute("aria-label", "Agrandir la photo " + (i + 1));

    const img = document.createElement("img");
    img.alt = photo.title || "Photo " + (i + 1);
    img.decoding = "async";
    img.width = photo.w;
    img.height = photo.h;
    img.dataset.src = largeUrl(photo.file);
    // La largeur est limitée pour que la photo entière tienne dans l'écran.
    btn.style.setProperty("--ratio", photo.w / photo.h);
    lazyObserver.observe(img);

    btn.appendChild(img);
    btn.dataset.category = photo.category;
    btn.addEventListener("click", () => openViewer(i));
    grid.appendChild(btn);
  });
}

// ---------- Catégories et vidéos ----------
// Photos de la catégorie affichée : le visualiseur ne parcourt que celles-ci.
let visible = typeof PHOTOS !== "undefined" ? PHOTOS : [];

const filters = document.getElementById("filters");
if (grid && filters) {
  const videos = document.getElementById("video-list");
  VIDEOS.forEach((name, i) => {
    const video = document.createElement("video");
    video.src = "images/videos/" + encodeURIComponent(name) + ".mp4";
    video.poster = "images/videos/" + encodeURIComponent(name) + ".jpg";
    video.controls = true;
    video.muted = !VIDEOS_WITH_SOUND.includes(name);
    video.loop = true;
    video.playsInline = true;
    video.preload = "none";
    video.setAttribute("aria-label", "Vidéo " + (i + 1));
    videos.appendChild(video);
  });
  // Les vidéos s'insèrent dans le défilement, à leur place dans l'ordre des catégories.
  const after = PHOTOS.findIndex((p) => rank(p.category) > rank("videos"));
  grid.insertBefore(videos, grid.children[after] || null);

  const caption = document.getElementById("filter-caption");
  const title = document.getElementById("page-title");
  const choose = (key) => {
    visible = PHOTOS.filter((p) => key === "tout" || p.category === key);
    grid.querySelectorAll(":scope > button").forEach((btn) => {
      btn.hidden = !(key === "tout" || btn.dataset.category === key);
    });
    videos.hidden = !(key === "tout" || key === "videos");
    if (videos.hidden) videos.querySelectorAll("video").forEach((v) => v.pause());
    const cat = CATEGORIES.find(([k]) => k === key);
    const count = key === "videos" ? VIDEOS.length + " vidéos" : visible.length + " photos";
    title.textContent = cat ? cat[1] : "Galerie";
    caption.textContent = [cat && cat[2], count].filter(Boolean).join(" · ");
    [...filters.children].forEach((b) => b.setAttribute("aria-pressed", b.dataset.key === key));
  };

  const choices = [["tout", "Tout"], ...CATEGORIES];
  choices.forEach(([key, label]) => {
    const b = document.createElement("button");
    b.type = "button";
    const n = choices.findIndex(([k]) => k === key);
    if (n > 0) {
      const num = document.createElement("i");
      num.textContent = String(n).padStart(2, "0");
      b.append(num);
    }
    b.append(label);
    b.dataset.key = key;
    b.addEventListener("click", () => choose(key));
    filters.appendChild(b);
  });
  // Permet d'arriver directement sur une catégorie : gallery.html#sport
  const fromHash = () => {
    const key = location.hash.slice(1);
    choose(choices.some(([k]) => k === key) ? key : "tout");
  };
  window.addEventListener("hashchange", fromHash);
  fromHash();
}

// ---------- Visualiseur plein écran ----------
let current = 0;
let lastFocus = null;

if (viewer) {
  const vImg = viewer.querySelector("img");
  const count = viewer.querySelector(".count");
  const caption = viewer.querySelector(".caption");

  const show = (i) => {
    current = (i + visible.length) % visible.length;
    const photo = visible[current];
    vImg.classList.add("loading");
    vImg.onload = () => vImg.classList.remove("loading");
    vImg.src = largeUrl(photo.file);
    vImg.alt = photo.title || "Photo " + (current + 1);
    caption.textContent = photo.camera || "";
    count.textContent = current + 1 + " / " + visible.length;
    // Précharge les voisines pour une navigation fluide.
    [current + 1, current - 1].forEach((n) => {
      new Image().src = largeUrl(visible[(n + visible.length) % visible.length].file);
    });
  };

  window.openViewer = (i) => {
    lastFocus = document.activeElement;
    viewer.classList.add("open");
    document.body.classList.add("no-scroll");
    show(visible.indexOf(PHOTOS[i]));
    viewer.querySelector(".close").focus();
  };

  const close = () => {
    viewer.classList.remove("open");
    document.body.classList.remove("no-scroll");
    viewer.querySelector("img").removeAttribute("src");
    if (lastFocus) lastFocus.focus();
  };

  viewer.querySelector(".prev").addEventListener("click", () => show(current - 1));
  viewer.querySelector(".next").addEventListener("click", () => show(current + 1));
  viewer.querySelector(".close").addEventListener("click", close);
  viewer.addEventListener("click", (e) => { if (e.target === viewer) close(); });

  document.addEventListener("keydown", (e) => {
    if (!viewer.classList.contains("open")) return;
    if (e.key === "ArrowRight") show(current + 1);
    else if (e.key === "ArrowLeft") show(current - 1);
    else if (e.key === "Escape") close();
  });

  // Balayage tactile
  let startX = null;
  viewer.addEventListener("touchstart", (e) => { startX = e.touches[0].clientX; }, { passive: true });
  viewer.addEventListener("touchend", (e) => {
    if (startX === null) return;
    const dx = e.changedTouches[0].clientX - startX;
    if (Math.abs(dx) > 50) show(current + (dx < 0 ? 1 : -1));
    startX = null;
  });
}
