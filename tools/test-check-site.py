#!/usr/bin/env python3
"""Small offline negative fixtures for the published-tree guard."""
import importlib.util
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
        self.assertEqual(check_site.check(self.site)[0], 7)

    def test_missing_invitation_fallback(self):
        (self.site / "404.html").unlink()
        with self.assertRaisesRegex(ValueError, "missing invitation fallback"):
            check_site.check(self.site)

    def test_wrong_pages_domain(self):
        self.write("CNAME", "example.invalid")
        with self.assertRaisesRegex(ValueError, "wrong Pages domain"):
            check_site.check(self.site)

    def test_wrong_legal_canonical(self):
        self.write("privacy/index.html", '<link rel="canonical" href="https://example.invalid/privacy/">')
        with self.assertRaisesRegex(ValueError, "missing page/canonical"):
            check_site.check(self.site)

    def test_missing_legal_page(self):
        (self.site / "account/delete/index.html").unlink()
        with self.assertRaisesRegex(ValueError, "missing page/canonical"):
            check_site.check(self.site)

    def test_unfilled_placeholder(self):
        self.write("i/index.html", "<p>[확인 필요]</p>")
        with self.assertRaisesRegex(ValueError, "unfilled placeholder"):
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
