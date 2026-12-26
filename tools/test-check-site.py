#!/usr/bin/env python3
"""Small offline negative fixtures for the published-tree guard."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

module = importlib.util.spec_from_file_location("check_site", Path(__file__).with_name("check-site.py"))
check_site = importlib.util.module_from_spec(module)
module.loader.exec_module(check_site)


class StaticContractTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.site = Path(self.tmp.name)
        self.apple = {"applinks": {"details": [{"appIDs": [check_site.APPLE_APP], "components": [{"/": "/i/*"}]}]}}
        self.android = [{"relation": ["delegate_permission/common.handle_all_urls"], "target": {
            "namespace": "android_app", "package_name": check_site.ANDROID_PACKAGE,
            "sha256_cert_fingerprints": sorted(check_site.ANDROID_FINGERPRINTS)}}]
        self.write(".well-known/apple-app-site-association", json.dumps(self.apple))
        self.write(".well-known/assetlinks.json", json.dumps(self.android))
        self.write(".nojekyll", "")
        self.write("CNAME", "heycale.com\n")
        self.write("robots.txt", "Sitemap: https://heycale.com/sitemap.xml\n")
        self.write("404.html", "<a href='/i/'>Invitation</a>")
        self.write("i/index.html", "<p>Invitation</p>")
        for route in check_site.REQUIRED_PAGES:
            self.write(route.strip("/") + "/index.html" if route != "/" else "index.html",
                       f'<link rel="canonical" href="https://heycale.com{route}"><h1 id="main">Page</h1>')
        self.write("sitemap.xml", '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
                   ''.join(f'<url><loc>https://heycale.com{p}</loc></url>' for p in sorted(check_site.REQUIRED_PAGES)) +
                   '</urlset>')

    def write(self, file, content):
        path = self.site / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def test_exact_fixture(self):
        self.assertEqual(check_site.check(self.site)[0], 6)

    def test_missing_association(self):
        (self.site / ".well-known/assetlinks.json").unlink()
        with self.assertRaises(FileNotFoundError):
            check_site.check(self.site)

    def test_wrong_ios_scope(self):
        self.apple["applinks"]["details"][0]["components"][0]["/"] = "/*"
        self.write(".well-known/apple-app-site-association", json.dumps(self.apple))
        with self.assertRaisesRegex(ValueError, "scope"):
            check_site.check(self.site)

    def test_missing_android_key(self):
        self.android[0]["target"]["sha256_cert_fingerprints"].pop()
        self.write(".well-known/assetlinks.json", json.dumps(self.android))
        with self.assertRaisesRegex(ValueError, "signing key"):
            check_site.check(self.site)

    def test_missing_legal_page(self):
        (self.site / "account/delete/index.html").unlink()
        with self.assertRaisesRegex(ValueError, "missing page/canonical"):
            check_site.check(self.site)

    def test_missing_asset(self):
        self.write("i/index.html", '<img src="/assets/missing.png">')
        with self.assertRaisesRegex(ValueError, "missing local target"):
            check_site.check(self.site)

    def test_missing_legal_anchor(self):
        self.write("i/index.html", '<a href="/privacy/#missing">Privacy</a>')
        with self.assertRaisesRegex(ValueError, "missing anchor"):
            check_site.check(self.site)


if __name__ == "__main__":
    unittest.main()
