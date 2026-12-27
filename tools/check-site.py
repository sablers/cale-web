#!/usr/bin/env python3
"""Offline published-tree checks; never requests the live site or an app store."""
from html.parser import HTMLParser
from pathlib import Path
import sys
from urllib.parse import unquote, urljoin, urlsplit
import xml.etree.ElementTree as ET

ORIGIN = "https://heycale.com"
REQUIRED_PAGES = {"/", "/privacy/", "/support/", "/account/delete/", "/terms/"}
def require(condition, message):
    if not condition:
        raise ValueError(message)


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.links = []
        self.canonical = []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonical.append(attrs.get("href"))
        for key in ("href", "src"):
            if attrs.get(key):
                self.links.append(attrs[key])
        # The site uses ordinary URL/descriptor srcset candidates (not data URLs).
        if attrs.get("srcset") and not attrs["srcset"].startswith("data:"):
            self.links.extend(candidate.strip().split()[0] for candidate in attrs["srcset"].split(",") if candidate.strip())


def path_for(site, url_path):
    path = site / unquote(url_path).lstrip("/")
    require(path.resolve().is_relative_to(site.resolve()), "link outside publish tree")
    return path / "index.html" if path.is_dir() else path


def routes(site):
    require((site / ".nojekyll").is_file(), "missing .nojekyll")
    require((site / "CNAME").read_text().strip() == "heycale.com", "wrong Pages domain")
    require((site / "404.html").is_file() and (site / "i/index.html").is_file(), "missing invitation fallback")
    sitemap = ET.parse(site / "sitemap.xml")
    urls = [element.text for element in sitemap.findall("{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    require(len(urls) == len(set(urls)) and {ORIGIN + p for p in REQUIRED_PAGES} <= set(urls),
            "missing or duplicated public/legal sitemap URL")
    for url in urls:
        parts = urlsplit(url)
        require(parts.scheme == "https" and parts.netloc == "heycale.com" and not parts.query and not parts.fragment,
                "unexpected sitemap URL")
        page = path_for(site, parts.path)
        require(page.is_file() and Page(page).canonical == [url], f"missing page/canonical: {url}")
    require("Sitemap: " + ORIGIN + "/sitemap.xml" in (site / "robots.txt").read_text().splitlines(),
            "missing robots sitemap")


def local_links(site):
    pages = {path: Page(path) for path in site.rglob("*.html")}
    for path in pages:
        require("[확인 필요]" not in path.read_text(encoding="utf-8"), f"{path.relative_to(site)}: unfilled placeholder")
    count = 0
    for path, page in pages.items():
        base = ORIGIN + "/" + path.relative_to(site).as_posix()
        for link in page.links:
            url = urlsplit(urljoin(base, link))
            if url.scheme != "https" or url.netloc != "heycale.com":
                continue  # External links are not fetched or claimed available.
            target = path_for(site, url.path)
            require(target.is_file(), f"{path.relative_to(site)}: missing local target {link}")
            if url.fragment and target in pages:
                require(unquote(url.fragment) in pages[target].ids, f"{path.relative_to(site)}: missing anchor {link}")
            count += 1
    return len(pages), count


def check(site):
    routes(site)
    return local_links(site)


if __name__ == "__main__":
    try:
        pages, links = check(Path(__file__).resolve().parents[1] / "site")
        print(f"Static contract passed: {pages} HTML pages, {links} local link references, required legal routes.")
    except (ValueError, OSError, KeyError, TypeError, ET.ParseError) as error:
        print(f"Static contract failed: {error}", file=sys.stderr)
        sys.exit(1)
