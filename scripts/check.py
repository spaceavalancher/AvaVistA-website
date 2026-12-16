#!/usr/bin/env python3
"""Check routes, local assets, fragments and core page metadata in a built site."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

from build_site import DOMAIN, NAV, OUT


class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.ids = set()
        self.urls = []
        self.headings = 0
        self.canonical = None
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if "id" in attrs:
            assert attrs["id"] not in self.ids, (self.path, attrs["id"])
            self.ids.add(attrs["id"])
        for attr in ("href", "src"):
            if attr in attrs:
                self.urls.append(attrs[attr])
        if tag == "h1":
            self.headings += 1
        if tag == "img":
            assert "alt" in attrs and "width" in attrs and "height" in attrs, self.path
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonical = attrs["href"]


documents = {path: Document(path) for path in OUT.rglob("*.html")}
expected = {OUT / "index.html", OUT / "404.html"} | {OUT / slug / "index.html" for slug in NAV}
assert expected <= documents.keys()
routes = set()
for path, doc in documents.items():
    route = "/" + path.relative_to(OUT).as_posix().removesuffix("index.html")
    assert doc.canonical == DOMAIN + route, path
    assert doc.headings == 1 and "main" in doc.ids, path
    if route.endswith("/"):
        routes.add(doc.canonical)
    for url in doc.urls:
        parsed = urlsplit(url)
        if parsed.scheme or parsed.netloc:
            continue
        target = path
        if parsed.path:
            raw = unquote(parsed.path)
            target = (OUT / raw.lstrip("/") if raw.startswith("/") else path.parent / raw).resolve()
            if target.is_dir():
                target /= "index.html"
        assert target.is_file() and target.is_relative_to(OUT), (path, url)
        if parsed.fragment:
            assert target in documents and unquote(parsed.fragment) in documents[target].ids, (path, url)

sitemap = ElementTree.parse(OUT / "sitemap.xml")
assert {node.text for node in sitemap.findall(".//{*}loc")} == routes
assert (OUT / ".nojekyll").is_file()
print(f"Verified {len(documents)} HTML pages, internal links, assets, fragments and sitemap.")
