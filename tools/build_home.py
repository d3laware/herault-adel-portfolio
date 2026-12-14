"""Génère index.html (page d'accueil) à partir des miniatures et de js/photos.js.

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
    ["DSC02200-Avec-accentuation-Bruit", "DSC03090-Avec-accentuation-Bruit", "P1080688-3", "DSC03213-Avec-accentuation-Bruit"],
    ["DSC03069-Avec-accentuation-Bruit", "P1120776-Avec-accentuation-Bruit", "DSC03259-Avec-accentuation-Bruit", "P1100753"],
]

# Matchs mis en avant : (clé de catégorie, titre, détail, photos).
MATCHES = [
    ("creteil", "US Créteil – Chambly FC", "Nationale 1 · 12.12.2026",
     ["DSC02144-Avec-accentuation-Bruit", "DSC02200-Avec-accentuation-Bruit", "DSC02462-Avec-accentuation-Bruit",
      "DSC03069-Avec-accentuation-Bruit", "DSC03116-Avec-accentuation-Bruit"]),
    ("u18", "U18 R1", "13.12.2026",
     ["DSC03154-Avec-accentuation-Bruit", "DSC03213-Avec-accentuation-Bruit", "DSC03259-Avec-accentuation-Bruit",
      "DSC03573-Avec-accentuation-Bruit", "DSC03661-Avec-accentuation-Bruit"]),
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
    return (f'<a href="{href}" style="flex-grow:{r:.4f}"><img src="images/thumbs/{name}.jpg" '
            f'width="{w}" height="{h}" alt=""{loading}></a>')


def counts() -> dict:
    text = (ROOT / "js" / "photos.js").read_text(encoding="utf-8")
    text = text.split("const HERO")[0]
    result = {}
    for cat in re.findall(r'category: "([a-z0-9]+)"', text):
        result[cat] = result.get(cat, 0) + 1
    result["videos"] = len(re.findall(r'^\s+"', (ROOT / "js" / "videos.js").read_text(encoding="utf-8"), re.M))
    return result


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
</body>
</html>
'''
    (ROOT / "index.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
