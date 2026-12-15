"""Génère index.html (page d'accueil) à partir des miniatures et de js/photos.js.

Génère aussi about.html (même bloc de présentation que l'accueil).

Usage (depuis le dossier du projet), après build_images.py :
    python tools/build_home.py

Pour changer les photos de l'accueil, modifier HERO et MATCHES ci-dessous.
"""
import re
from html import escape
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
THUMBS = ROOT / "images" / "thumbs"

# Deux rangées plein écran en haut de la page : l'étendue du travail (matchs, sport, portrait, paysage).
HERO = [
    ["DSC02764-Avec-accentuation-Bruit", "DSC02200-Avec-accentuation-Bruit", "P1080688-3", "DSC03213-Avec-accentuation-Bruit"],
    ["P1120262-Avec-accentuation-Bruit", "DSC03069-Avec-accentuation-Bruit", "DSC03259-Avec-accentuation-Bruit", "P1100753"],
]

# Photos recadrées en carré (1:1) dans la mosaïque.
SQUARE = {"DSC02764-Avec-accentuation-Bruit"}

# Matchs mis en avant : (clé de catégorie, titre, détail, photos).
MATCHES = [
    ("creteil", "US Créteil – Chambly FC", "Nationale 1 · 12.12.2026",
     ["DSC02144-Avec-accentuation-Bruit", "DSC02200-Avec-accentuation-Bruit", "DSC02462-Avec-accentuation-Bruit",
      "DSC03069-Avec-accentuation-Bruit", "DSC03116-Avec-accentuation-Bruit"]),
    ("u18", "U18 R1", "13.12.2026",
     ["DSC03154-Avec-accentuation-Bruit", "DSC03213-Avec-accentuation-Bruit", "DSC03259-Avec-accentuation-Bruit",
      "DSC03573-Avec-accentuation-Bruit", "DSC03661-Avec-accentuation-Bruit"]),
]

# Vidéos de l'accueil (avec le son) : (fichier sans extension, titre, détail).
FEATURED_VIDEOS = [
    ("12122026uscreteil", "US Créteil – Chambly FC", "Célébrations · 12.12.2026"),
    ("13122026vestiaireuscreteil", "U18 R1", "Vestiaire · 13.12.2026"),
]

# Index : (clé, titre, détail)
INDEX = [
    ("creteil", "Créteil – Chambly", "Nationale 1 / 12.12.2026"),
    ("u18", "U18 R1", "13.12.2026"),
    ("sport", "Sport", "Football / Basket"),
    ("portrait", "Portraits", ""),
    ("videos", "Vidéos", ""),
    ("paysage", "Paysages", "Mer / Nature / Ciel"),
    ("architecture", "Architecture", "Paris / Londres"),
    ("rue", "Street", ""),
]


def ratio(name: str) -> float:
    with Image.open(THUMBS / f"{name}.jpg") as im:
        return im.width / im.height


def figure(name: str, href: str, lazy: bool) -> str:
    r = ratio(name)
    with Image.open(THUMBS / f"{name}.jpg") as im:
        w, h = im.size
    loading = ' loading="lazy" decoding="async"' if lazy else ""
    style = "flex:0 0 auto;aspect-ratio:1/1" if name in SQUARE else f"flex-grow:{r:.4f}"
    return (f'<a href="{href}" style="{style}"><img src="images/thumbs/{name}.jpg" '
            f'width="{w}" height="{h}" alt=""{loading}></a>')


def counts() -> dict:
    text = (ROOT / "js" / "photos.js").read_text(encoding="utf-8")
    text = text.split("const HERO")[0]
    result = {}
    for cat in re.findall(r'category: "([a-z0-9]+)"', text):
        result[cat] = result.get(cat, 0) + 1
    result["videos"] = len(re.findall(r'^\s+"', (ROOT / "js" / "videos.js").read_text(encoding="utf-8"), re.M))
    return result


def profile(contact: bool) -> str:
    """Bloc de présentation en trois colonnes (accueil et page À propos)."""
    contact_html = """

        <h2>Contact</h2>
        <ul class="contact-links">
          <li><span>E-mail</span><a href="mailto:heraultadel@gmail.com">heraultadel@gmail.com</a></li>
          <li><span>Instagram</span><a href="https://instagram.com/adel.shoot">@adel.shoot</a></li>
        </ul>""" if contact else ""
    return f'''<div class="about-grid">

      <section class="about-col">
        <h2>Bonjour !</h2>
        <p>Je m'appelle Adel et je suis photographe et vidéographe en Île-de-France. Je photographie et je filme ce qui m'entoure : la lumière, les lieux, les instants qui passent.</p>
        <p>Le sport est au centre de mon travail : j'aime capter l'intensité d'un match, des tribunes jusqu'aux vestiaires.</p>
        <p>Je suis ouvert aux projets et collaborations en Île-de-France. Une question, une idée ? <a href="contact.html">Écrivez-moi</a>.</p>
      </section>

      <section class="about-col">
        <h2>Expérience</h2>
        <article class="job">
          <h3>US Créteil – Chambly FC</h3>
          <p class="when">Nationale 1 · 12.12.2026</p>
          <p class="missions">Missions :</p>
          <ul>
            <li>Photos d'avant-match et de match</li>
            <li>Tribunes et supporters</li>
            <li>Célébrations de fin de match</li>
          </ul>
        </article>
        <article class="job">
          <h3>U18 R1</h3>
          <p class="when">13.12.2026</p>
          <p class="missions">Missions :</p>
          <ul>
            <li>Photos de match</li>
            <li>Tunnel et entrée des joueurs</li>
            <li>Vestiaires</li>
          </ul>
        </article>
        <article class="job">
          <h3>Reportages photo</h3>
          <p class="when">Scoutisme et clubs de football</p>
          <p class="missions">Missions :</p>
          <ul>
            <li>Prise de vue au reflex</li>
            <li>Retouche sous Lightroom</li>
          </ul>
        </article>
        <p><a class="more" href="gallery.html#creteil">Voir les matchs</a></p>
      </section>

      <section class="about-col">
        <h2>Domaines de création</h2>
        <ul class="domains">
          <li><a href="gallery.html#sport">Sport</a></li>
          <li><a href="gallery.html#portrait">Portrait</a></li>
          <li><a href="gallery.html#rue">Street</a></li>
          <li><a href="gallery.html#paysage">Paysage</a></li>
          <li><a href="gallery.html#architecture">Architecture</a></li>
          <li><a href="gallery.html#videos">Vidéo</a></li>
        </ul>

        <h2>Logiciels</h2>
        <ul class="skills">
          <li><b>Lightroom</b> <span>retouche photo</span></li>
          <li><b>DaVinci Resolve</b> <span>montage vidéo</span></li>
        </ul>

        <h2>Matériel</h2>
        <ul class="skills">
          <li><b>Sony A7 III</b> <span>photo</span></li>
          <li><b>Lumix FZ45</b> <span>photo</span></li>
          <li><b>Casio EX-S10</b> <span>photo</span></li>
        </ul>
        <p class="note">Je filme en 4K. Pour des soucis d'upload, mes vidéos sont ici en 720p.</p>
        {contact_html}
      </section>

    </div>'''


def about_page() -> str:
    return f'''<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>À propos — Herault Adel</title>
  <meta name="description" content="Herault Adel, photographe et vidéographe en Île-de-France : formation, expérience, domaines de création, logiciels, matériel.">
  <link rel="stylesheet" href="css/style.css">
</head>
<body class="about">
  <header class="site-header">
    <a class="logo" href="index.html">Portfolio</a>
    <nav class="site-nav">
      <a href="gallery.html">Galerie</a>
      <a href="about.html" aria-current="page">À propos</a>
      <a href="contact.html">Contact</a>
    </nav>
  </header>
  <main class="page">
    <h1 class="page-title">À propos</h1>
    {profile(True)}
  </main>
  <footer class="site-footer">© <script>document.write(new Date().getFullYear())</script> — Tous droits réservés</footer>
</body>
</html>
'''


def main() -> None:
    n = counts()
    rows = "\n".join(
        '        <div class="hero-row">' + "".join(figure(name, "gallery.html", False) for name in row) + "</div>"
        for row in HERO
    )
    matches = ""
    for key, title, detail, photos in MATCHES:
        strip = "".join(figure(p, f"gallery.html#{key}", True) for p in photos)
        matches += f'''
      <article class="match">
        <header class="match-head">
          <h3>{escape(title)}</h3>
          <p>{escape(detail)} · {n[key]} photos</p>
        </header>
        <div class="strip">{strip}</div>
        <a class="more" href="gallery.html#{key}">Voir tout le match</a>
      </article>'''
    videos = "".join(f'''
        <figure class="home-video">
          <video controls playsinline preload="none" poster="images/videos/{name}.jpg" src="images/videos/{name}.mp4" aria-label="{escape(title)} — {escape(detail)}"></video>
          <figcaption><b>{escape(title)}</b> <span>{escape(detail)}</span></figcaption>
        </figure>''' for name, title, detail in FEATURED_VIDEOS)
    index = ""
    for i, (key, title, detail) in enumerate(INDEX, 1):
        unit = "vidéos" if key == "videos" else "photos"
        meta = " / ".join(x for x in (detail, f"{n[key]} {unit}") if x)
        index += f'''
        <li><a href="gallery.html#{key}">
          <span class="num">{i:02d}.</span>
          <span class="name">{escape(title)}</span>
          <span class="tags">{escape(meta)}</span>
        </a></li>'''

    html = f'''<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Herault Adel — Photographe &amp; vidéographe</title>
  <meta name="description" content="Herault Adel, photographe et vidéographe : matchs de Nationale 1 et U18, sport, portrait, rue, paysage.">
  <link rel="stylesheet" href="css/style.css">
</head>
<body class="home">
  <header class="site-header">
    <a class="logo" href="index.html">Portfolio</a>
    <nav class="site-nav">
      <a href="gallery.html">Galerie</a>
      <a href="about.html">À propos</a>
      <a href="contact.html">Contact</a>
    </nav>
  </header>
  <main>
    <section class="hero">
      <div class="hero-mosaic">
{rows}
      </div>
      <div class="hero-text">
        <h1>Herault Adel</h1>
        <p>Photographe &amp; vidéographe — matchs, sport, portrait, street, paysage</p>
      </div>
    </section>

    <section class="section" id="about">
    {profile(False)}
    </section>

    <section class="section" id="videos">
      <h2>En mouvement</h2>
      <p class="lead">Célébrations et vestiaires, en vidéo.</p>
      <div class="home-videos">{videos}
      </div>
      <p class="video-note">PS : je fais des vidéos en 4K, mais pour des soucis d'upload elles sont ici en 720p.</p>
    </section>

    <section class="section" id="matchs">
      <h2>Sur le terrain</h2>
      <p class="lead">Mes derniers matchs, des tribunes aux vestiaires.</p>{matches}
    </section>

    <section class="section" id="index">
      <h2>Index</h2>
      <p class="lead">Photo / Vidéo</p>
      <ol class="index">{index}
      </ol>
    </section>

    <section class="section closing">
      <h2>Un projet ?</h2>
      <p><a href="mailto:heraultadel@gmail.com">heraultadel@gmail.com</a> · <a href="https://instagram.com/adel.shoot">@adel.shoot</a></p>
    </section>
  </main>
  <footer class="site-footer">© <script>document.write(new Date().getFullYear())</script> — Tous droits réservés</footer>
  <script>
    // Une seule vidéo à la fois : lancer l'une met l'autre en pause.
    const videos = document.querySelectorAll(".home-video video");
    videos.forEach((v) => v.addEventListener("play", () => videos.forEach((o) => o !== v && o.pause())));
  </script>
</body>
</html>
'''
    (ROOT / "index.html").write_text(html, encoding="utf-8")
    (ROOT / "about.html").write_text(about_page(), encoding="utf-8")


if __name__ == "__main__":
    main()
