#!/usr/bin/env python3
"""Build the static site or serve it locally using Python's standard library."""
import argparse
import html
import http.server
import json
from pathlib import Path
import re
import shutil
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "_site"
DOMAIN = "https://avavista.geophysx.edu.eu.org"
REPO = "https://github.com/adakite/AvaVistA-preview"
RELEASES = REPO + "/releases"
INSTALLATION = REPO + "/blob/main/INSTALLATION.md"
ASSET_ROOT = RELEASES + "/download"
NAV = {
    "studio": "Studio", "download": "Downloads", "documentation": "Documentation",
    "tutorials": "Tutorials", "gallery": "Gallery", "models": "Models",
    "science": "Science", "releases": "Releases", "about": "About",
}
DESCRIPTION = "GPU-accelerated scientific visualization and analysis environment for avalanche and landslide simulations."
PAGES = {}


def read(name):
    return json.loads((ROOT / "content" / (name + ".json")).read_text())


def escape(value):
    return html.escape(str(value), quote=True)


def link(label, url, style=""):
    return f'<a class="{escape(style)}" href="{escape(url)}">{escape(label)}</a>'


def intro(title, text, label=None):
    kicker = f'<p class="eyebrow">{escape(label)}</p>' if label else ""
    return f'<header class="intro">{kicker}<h1>{escape(title)}</h1><p class="lead">{escape(text)}</p></header>'


def figure(item, hero=False):
    mode = 'fetchpriority="high"' if hero else 'loading="lazy"'
    return (
        f'<img src="/assets/{escape(item["image"])}" width="{int(item["width"])}" '
        f'height="{int(item["height"])}" alt="{escape(item["alt"])}" {mode} decoding="async">'
    )


def page(path, title, description, body):
    PAGES[path] = (title, description, body)


def list_items(items):
    return "".join(f"<li>{escape(item)}</li>" for item in items)


def release_link(release):
    return f'{RELEASES}/tag/{quote(release["version"], safe="")}'


def asset_link(release, name):
    return f'{ASSET_ROOT}/{quote(release["version"], safe="")}/{quote(name, safe="")}'


def catalogue():
    return "".join(
        f'<article class="entry"><h3>{link(title, url)}</h3><p>{escape(text)}</p></article>'
        for title, text, url in read("resources")
    )


def build_pages():
    releases = read("releases")
    current = releases[0] if releases else None
    gallery = read("gallery")
    hero = gallery[0]
    release_strip = (
        f'<span>{escape(current["status"])} <strong>{escape(current["version"])}</strong></span>'
        f'{link("Release notes ↗", "/releases/")}' if current else link("GitHub Releases ↗", RELEASES)
    )
    products = "".join(
        f'<article><p class="eyebrow">{escape(status)}</p>'
        f'<h3>{link(name, url) if url else escape(name)}</h3><p>{escape(text)}</p></article>'
        for name, status, text, url in read("products")
    )
    page("/", "AvaVistA", DESCRIPTION, f'''
<section class="hero">
  <div class="hero-copy"><p class="eyebrow">Scientific visualization</p><h1>AvaVistA</h1>
  <p class="lead">{DESCRIPTION}</p>
  <div class="actions">{link("Download Studio ↓", "/download/", "button primary")}
  {link("Documentation", "/documentation/", "button")}</div>
  {link("Browse tutorials →", "/tutorials/", "quiet")}</div>
  <figure class="hero-image">{figure(hero, hero=True)}
  <figcaption>{escape(hero["model"])} <span>{escape(hero["quantity"])} · Historical preview</span></figcaption></figure>
</section>
<div class="release-strip">{release_strip}</div>
<section class="section"><div class="section-head"><h2>Explore the ecosystem</h2>
{link("Public distribution ↗", REPO)}</div><div class="columns">{products}</div></section>
<section class="section context"><h2>Research context</h2><p>AvaVistA is developed by Antoine Lucas (IPGP / CNRS) within the PHYGRAV platform for hydro-gravitational hazards.</p>{link("Science and reproducibility →", "/science/")}</section>''')

    scope = read("studio")
    page("/studio/", "AvaVistA Studio", DESCRIPTION,
         intro("AvaVistA Studio", DESCRIPTION, scope["release"]) + '''
''')

    downloads = ""
    if current:
        cards = []
        for asset in current.get("assets", []):
            restriction = asset.get("restriction")
            action = link("Read release notes ↗", release_link(current)) if restriction else link(
                "Download package ↓", asset_link(current, asset["file"]), "button"
            )
            cards.append(f'''<article class="entry package"><h3>{escape(asset["platform"])}</h3>
<p class="mono">{escape(asset["arch"])} · {escape(asset["size"])}</p>
<p>{escape(restriction or asset.get("note", ""))}</p>{action}
<details><summary>SHA-256 and file name</summary><p><code>{escape(asset["file"])}</code></p>
<p><code>{escape(asset["sha256"] or "See upstream checksums")}</code></p>
{link("Download SHA-256 file ↓", asset_link(current, asset["checksum_file"])) if asset.get("checksum_file") else ""}</details></article>''')
        checksum = current.get("checksums")
        downloads = f'''<section class="section"><h2>{escape(current["title"])}</h2>
<p class="mono">{escape(current["version"])} · {escape(current["date"])} · {escape(current["status"])}</p><p>{escape(current["note"])}</p>
<div class="grid">{''.join(cards)}</div></section>
<div class="actions">{link("Upstream installation instructions ↗", INSTALLATION, "button")}
{link("Published SHA-256 list ↗", asset_link(current, checksum), "button") if checksum else ""}</div>'''
    page("/download/", "Download AvaVistA Studio", "Public packages and installation information.",
         intro("Download Studio", "Public packages, platform notes and SHA-256 checksums.") + downloads +
         f'<p class="fallback">{link("All downloads on GitHub Releases ↗", RELEASES)}</p>')
    page("/releases/", "Release notes", "Public AvaVistA Studio release history.",
         intro("Release notes", "Public releases and their official notes on GitHub.") +
         "".join(f'''<article class="entry"><p class="eyebrow">{escape(item["status"])}</p>
<h2>{escape(item["title"])}</h2><p class="mono">{escape(item["version"])} · {escape(item["date"])}</p>
<p>{escape(item["note"])}</p>{link("Official release ↗", release_link(item))}</article>''' for item in releases) +
         f'<p>{link("GitHub Releases ↗", RELEASES)}</p>')

    docs = []
    for doc in read("documentation"):
        if not re.fullmatch(r"[a-z0-9-]+", doc["slug"]):
            raise ValueError("Invalid documentation slug")
        path = f'/documentation/{doc["slug"]}/'
        docs.append(f'''<article class="entry"><h2>{link(doc["version"], path)}</h2>
<p class="mono">{escape(doc["tag"])}</p><div class="actions">{link("Read HTML guide →", path)}
{link("Read upstream user guide ↗", doc["guide"]) if doc.get("guide") else ""}
{link("Download PDF ↓", doc["pdf"]) if doc.get("pdf") else ""}</div></article>''')
        page(path, doc["version"], "Versioned installation and scientific user guide.",
             intro(doc["version"], doc["tag"], "Documentation") +
             '<article class="reading">' + (ROOT / "content" / doc["file"]).read_text() +
             f'<p>{link("Upstream installation notes ↗", doc["installation"])}</p></article>')
    page("/documentation/", "Documentation", "Versioned user guides and scientific reference.",
         intro("Documentation", "Installation, model formats and scientific interpretation by software version.") +
         f'<p>{link("Installation for the current binary preview ↗", INSTALLATION, "button")}</p>' + "".join(docs) + '''
<section class="section"><h2>Reference</h2><div class="columns">
<article><h3><a href="/models/">Supported formats →</a></h3><p>Native profiles and model-specific limitations.</p></article>
<article><h3><a href="/science/">Scientific reference →</a></h3><p>Interpretation, reproducibility and citation.</p></article>
<article><h3><a href="/tutorials/">Tutorials and cases →</a></h3><p>Upstream examples for further exploration.</p></article></div></section>''')

    tutorials = []
    for entry in read("tutorials"):
        slug = entry["slug"]
        video = entry.get("youtube")
        if not re.fullmatch(r"[a-z0-9-]+", slug) or (video and not re.fullmatch(r"[A-Za-z0-9_-]{11}", video)):
            raise ValueError("Invalid tutorial slug or video ID")
        path = f"/tutorials/{slug}/"
        details = f'{entry["difficulty"]} · {entry["duration"]} · {entry["version"]}'
        tutorials.append(f'<article class="entry"><h2>{link(entry["title"], path)}</h2><p>{escape(details)}</p><p>{escape(entry["description"])}</p></article>')
        player = ""
        if video:
            player = f'''<div class="player"><button class="button" type="button" data-video="{video}">Load YouTube video</button>
<p>Loading the video connects to YouTube.</p></div><p>{link("Watch on YouTube ↗", f"https://www.youtube.com/watch?v={video}")}</p>'''
        page(path, entry["title"], entry["description"],
             intro(entry["title"], entry["description"], details) + player +
             f'''<section class="reading"><h2>Instructions</h2><ol>{list_items(entry["steps"])}</ol>
<h2>Expected output</h2><p>{escape(entry["output"])}</p><div class="actions">
{link("Associated dataset ↗", entry["dataset"]) if entry.get("dataset") else ""}
{link("Related documentation", entry["documentation"])}</div></section>''')
    page("/tutorials/", "Tutorials", "Workflow tutorials and example simulation cases.",
         intro("Tutorials", "Workflow demonstrations and example simulation cases.") +
         ("".join(tutorials) or '<p class="notice">Dedicated tutorial videos are not yet published. Start with the <a href="/documentation/">versioned guide</a>.</p>') +
         '<section class="section"><h2>Example cases and upstream data</h2>' + catalogue() + '</section>')

    page("/gallery/", "Gallery", "Authentic AvaVistA views with simulation provenance.",
         intro("Gallery", "Scientific views from the AvaVistA preview lineage.") + '<div class="grid gallery">' +
         "".join(f'''<figure class="entry"><a class="image-link" href="/assets/{escape(item["image"])}">{figure(item)}</a>
<figcaption><p class="eyebrow">{escape(item["model"])}</p><h2>{escape(item["title"])}</h2>
<p><strong>{escape(item["quantity"])}</strong></p><p>{escape(item["context"])}</p>
<p class="muted">{escape(item["source"])}</p>{link("Related reference →", item["related"])}</figcaption></figure>'''
                 for item in gallery) + '</div>')

    page("/models/", "Supported models", "Qualified simulation output profiles in AvaVistA Studio.",
         intro("Supported models", "Qualified output profiles from independently developed simulation families.", scope["release"]) +
         "".join(f'''<article class="entry"><p class="eyebrow">Documented output profile</p>
<h2>{escape(name)}</h2><p>{escape(text)}</p><p class="muted">{escape(credit)}</p>{link("Original model project ↗", url)}</article>'''
                 for name, credit, url, text in read("models")) +
         f'<p class="notice">Other readers and plugins have no verified public support listing. {link("Upstream capability matrix ↗", REPO + "/blob/main/FEATURES.md")}</p>')

    publications = "".join(f'''<article class="entry"><p class="eyebrow">{escape(authors)}</p>
<h3>{link(title, url)}</h3><p>{escape(context)}</p></article>'''
                           for authors, title, url, context in read("publications"))
    citations = "".join(link(label, url, "button") for label, url in read("citation"))
    page("/science/", "Science and research", "Scientific interpretation, reproducibility and related research.",
         intro("Science and research", "Explore the dynamics of gravity-driven flows while preserving the meaning of native model output.") +
         f'''<section class="reading"><h2>Scientific interpretation</h2>
<p>Units, spatial support, reference frame and native sample times are part of each quantity. Keep reconstructed geometry and display transformations separate from solver output. The derivative of centre-of-mass position and mass-weighted material velocity have different meanings. A force interpretation of a momentum derivative requires a qualified balance.</p>
<h2>Validation and reproducibility</h2><p>The public release records baseline fixture and packaging checks. The scope of those checks is described in the <a href="/releases/">release notes</a>. To reproduce an analysis, record the solver and output profile, Studio version, units, data provenance, time axis, display settings and diagnostic assumptions.</p>
<h2>Citing AvaVistA</h2><p>Identify the version you used and cite the solver and dataset separately.</p>
<div class="actions">{citations}</div></section>
<section class="section"><h2>Related research</h2>{publications}</section>''')
    page("/about/", "About AvaVistA", "AvaVistA project authorship, affiliations and licensing.",
         intro("About AvaVistA", "Scientific software for the exploration of avalanches and landslides.") +
         f'''<section class="reading"><h2>Project and affiliations</h2><p>AvaVistA is developed by Antoine Lucas at the Institut de physique du globe de Paris (IPGP) and CNRS within the PHYGRAV platform.</p>
<ul><li>{link("geophysX ↗", "https://geophysx.edu.eu.org")}</li><li>{link("PHYGRAV Platform ↗", "https://phygrav.ipgp.fr/")}</li>
<li>{link("Public acknowledgments ↗", REPO + "/blob/main/ACKNOWLEDGMENTS.md")}</li></ul>
<h2>License</h2><p>Original AvaVistA software components are MIT licensed. Bundled dependencies carry their own notices. See the {link("software license ↗", REPO + "/blob/main/LICENSE")} and notices accompanying each public release.</p>
<h2>Contact</h2><p>{link("lucas@ipgp.fr", "mailto:lucas@ipgp.fr")} · {link("Report an issue ↗", REPO + "/issues")}</p></section>''')
    page("/404.html", "Page not found", "AvaVistA page not found.",
         intro("Page not found", "Use the site navigation or return to the homepage.") + link("Return home →", "/", "button"))


def render(path, title, description, body):
    section = path.strip("/").split("/")[0]
    nav = "".join(
        f'<a href="/{slug}/"{" aria-current=page" if section == slug else ""}>{name}</a>' for slug, name in NAV.items()
    )
    full_title = title if path == "/" else f"{title} · AvaVistA"
    canonical = DOMAIN + path
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(full_title)}</title><meta name="description" content="{escape(description)}">
<link rel="canonical" href="{escape(canonical)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="AvaVistA">
<meta property="og:title" content="{escape(full_title)}"><meta property="og:description" content="{escape(description)}">
<meta property="og:url" content="{escape(canonical)}"><meta property="og:image" content="{DOMAIN}/assets/flow.webp">
<meta property="og:image:alt" content="Historical AvaVistA simulation viewport">
<link rel="icon" href="/assets/favicon.png" type="image/png"><link rel="stylesheet" href="/assets/site.css">
<script defer src="/assets/video.js"></script></head><body>
<a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="wrap header-inner">
<a class="brand" href="/"><img src="/assets/icon.png" width="38" height="38" alt="">AvaVistA</a>
<nav aria-label="Main navigation">{nav}</nav></div></header>
<main id="main" class="wrap {'home' if path == '/' else ''}" tabindex="-1">{body}</main>
<footer class="site-footer"><div class="wrap footer-inner"><span>AvaVistA · Scientific software</span>
<a href="https://geophysx.edu.eu.org">geophysX ↗</a><a href="https://phygrav.ipgp.fr/">PHYGRAV ↗</a>
<a href="{REPO}">GitHub ↗</a></div></footer></body></html>
'''


def build():
    build_pages()
    OUT.mkdir(exist_ok=True)
    for old in OUT.iterdir():
        if old.is_dir() and not old.is_symlink():
            shutil.rmtree(old)
        else:
            old.unlink()
    shutil.copytree(ROOT / "assets", OUT / "assets")
    for path, content in PAGES.items():
        dest = OUT / (path.lstrip("/") + ("index.html" if path.endswith("/") else ""))
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(render(path, *content), encoding="utf-8")
    sitemap = "\n".join(f"<url><loc>{escape(DOMAIN + path)}</loc></url>" for path in PAGES if path.endswith("/"))
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sitemap}\n</urlset>\n')
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
    (OUT / ".nojekyll").touch()
    print(f"Built {len(PAGES)} pages in {OUT.name}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["build", "preview"])
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    build()
    if args.command == "preview":
        from functools import partial

        handler = partial(http.server.SimpleHTTPRequestHandler, directory=OUT)
        with http.server.ThreadingHTTPServer(("127.0.0.1", args.port), handler) as server:
            print(f"http://127.0.0.1:{args.port}/", flush=True)
            server.serve_forever()
