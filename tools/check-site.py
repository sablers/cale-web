#!/usr/bin/env python3
"""Offline published-tree checks; never requests the live site or an app store."""
import json
from html.parser import HTMLParser
from pathlib import Path
import sys
from urllib.parse import unquote, urljoin, urlsplit
import xml.etree.ElementTree as ET

ORIGIN = "https://heycale.com"
REQUIRED_PAGES = {"/", "/privacy/", "/support/", "/account/delete/"}
APPLE_APP = "4H4Z446LHS.com.sablers.caly"
ANDROID_PACKAGE = "com.sablers.cale"
# Reviewed Play signing keys (three) and upload key. Intentional rotation requires updating
# this test alongside assetlinks.json, not silently accepting an arbitrary key.
ANDROID_FINGERPRINTS = {
    "0A:97:98:82:38:DA:32:B7:2B:F6:96:02:17:49:2B:D1:F9:24:5F:45:8A:BC:55:53:95:58:DA:D1:08:7E:44:B2",
    "CD:9C:71:9E:16:1E:98:19:F4:A9:B5:44:8F:35:E4:67:EB:F6:DC:96:9D:AE:37:2D:76:9F:F8:B0:9D:BA:B4:D2",
    "58:60:A6:B4:A8:27:10:64:BA:3E:4C:C0:B0:05:BE:13:EF:D0:EC:FA:72:9F:F0:85:55:6B:FA:50:8A:84:6B:0D",
    "BC:D6:8A:EE:28:1A:15:4A:CF:85:0F:78:7D:03:9E:75:BC:91:7B:6A:54:BA:50:34:1A:4B:AC:2D:70:F2:5D:90",
}

def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    def unique(pairs):
        value = dict(pairs)
        require(len(value) == len(pairs), f"duplicate JSON key: {path}")
        return value
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def associations(site):
    apple = read_json(site / ".well-known/apple-app-site-association")
    require(set(apple) == {"applinks"} and set(apple["applinks"]) == {"details"}, "unexpected iOS association structure")
    details = apple["applinks"]["details"]
    require(len(details) == 1 and set(details[0]) == {"appIDs", "components"} and details[0]["appIDs"] == [APPLE_APP], "wrong iOS app ID or rule structure")
    rules = details[0]["components"]
    require(len(rules) == 1 and {k: v for k, v in rules[0].items() if k != "comment"} == {"/": "/i/*"},
            "unexpected iOS association scope")
    android = read_json(site / ".well-known/assetlinks.json")
    require(len(android) == 1 and android[0]["relation"] == ["delegate_permission/common.handle_all_urls"],
            "unexpected Android App Links relation")
    target = android[0]["target"]
    require(target["namespace"] == "android_app" and target["package_name"] == ANDROID_PACKAGE,
            "wrong Android package")
    fingerprints = target["sha256_cert_fingerprints"]
    require(len(fingerprints) == len(ANDROID_FINGERPRINTS) and set(fingerprints) == ANDROID_FINGERPRINTS,
            "unexpected Android signing key set")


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
    associations(site)
    routes(site)
    return local_links(site)


if __name__ == "__main__":
    try:
        pages, links = check(Path(__file__).resolve().parents[1] / "site")
        print(f"Static contract passed: {pages} HTML pages, {links} local link references, both app association files.")
    except (ValueError, OSError, KeyError, TypeError, ET.ParseError) as error:
        print(f"Static contract failed: {error}", file=sys.stderr)
        sys.exit(1)
