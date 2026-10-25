const largeUrl = (file) => "images/large/" + encodeURIComponent(file);
const thumbUrl = (file) => "images/thumbs/" + encodeURIComponent(file);
const heroUrl = (file) => "images/hero/" + encodeURIComponent(file);

// ---------- Accueil : photos côte à côte ----------
const heroRow = document.getElementById("hero-row");
if (heroRow) {
  HERO.forEach((h) => {
    const img = document.createElement("img");
    img.alt = "";
    img.src = heroUrl(h.file);
    img.width = h.w;
    img.height = h.h;
    // La largeur de chaque photo est proportionnelle à son format : toutes ont la même hauteur.
    img.style.flexGrow = h.w / h.h;
    img.style.flexBasis = "0";
    heroRow.appendChild(img);
  });
}

// ---------- Galerie ----------
const grid = document.getElementById("grid");
const viewer = document.getElementById("viewer");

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
    { rootMargin: "200px" }
  );

  PHOTOS.forEach((photo, i) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.setAttribute("aria-label", "Agrandir la photo " + (i + 1));

    const img = document.createElement("img");
    img.alt = photo.title || "Photo " + (i + 1);
    img.loading = "lazy";
    img.decoding = "async";
    img.width = photo.w;
    img.height = photo.h;
    img.dataset.src = thumbUrl(photo.file);
    lazyObserver.observe(img);

    btn.appendChild(img);
    btn.addEventListener("click", () => openViewer(i));
    grid.appendChild(btn);
  });
}

// ---------- Visualiseur plein écran ----------
let current = 0;
let lastFocus = null;

if (viewer) {
  const vImg = viewer.querySelector("img");
  const count = viewer.querySelector(".count");
  const caption = viewer.querySelector(".caption");

  const show = (i) => {
    current = (i + PHOTOS.length) % PHOTOS.length;
    const photo = PHOTOS[current];
    vImg.classList.add("loading");
    vImg.onload = () => vImg.classList.remove("loading");
    vImg.src = largeUrl(photo.file);
    vImg.alt = photo.title || "Photo " + (current + 1);
    caption.textContent = photo.camera || "";
    count.textContent = current + 1 + " / " + PHOTOS.length;
    // Précharge les voisines pour une navigation fluide.
    [current + 1, current - 1].forEach((n) => {
      new Image().src = largeUrl(PHOTOS[(n + PHOTOS.length) % PHOTOS.length].file);
    });
  };

  window.openViewer = (i) => {
    lastFocus = document.activeElement;
    viewer.classList.add("open");
    document.body.classList.add("no-scroll");
    show(i);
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
