#!/usr/bin/env python3
"""Verifica descoberta e consistência do mapa XML e das páginas públicas."""
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit
import unittest
import xml.etree.ElementTree as ET

from build_site import DOCS, PUBLIC_URLS, SITE_URL


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.meta = {}
        self.canonical = []
        self.links = []
        self.ids = set()
        self.title = ""
        self.in_title = False
        self.lang = ""
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang", "")
        elif tag == "title":
            self.in_title = True
        elif tag == "meta":
            key = a.get("name") or a.get("property")
            if key:
                self.meta.setdefault(key, []).append(a.get("content", ""))
        elif tag == "link" and a.get("rel") == "canonical":
            self.canonical.append(a.get("href"))
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])
        if "id" in a:
            self.ids.add(a["id"])

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data


def public_file(url):
    return DOCS / (url + "index.html" if not url or url.endswith("/") else url)


class SEOTest(unittest.TestCase):
    def test_sitemap_exact_public_pages(self):
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        root = ET.parse(DOCS / "sitemap.xml").getroot()
        urls = [x.text for x in root.findall("s:url/s:loc", ns)]
        self.assertEqual(urls, [SITE_URL + url for url in PUBLIC_URLS])
        self.assertEqual(len(urls), len(set(urls)))

    def test_page_metadata(self):
        titles, descriptions = set(), set()
        for url in PUBLIC_URLS:
            with self.subTest(url=url):
                page = Page(public_file(url))
                self.assertEqual(page.lang, "pt-BR")
                self.assertTrue(page.title)
                self.assertNotIn(page.title, titles)
                titles.add(page.title)
                description = page.meta["description"]
                self.assertEqual(len(description), 1)
                self.assertTrue(description[0])
                self.assertNotIn(description[0], descriptions)
                descriptions.add(description[0])
                self.assertEqual(page.canonical, [SITE_URL + url])
                self.assertEqual(page.meta["robots"], ["index, follow"])
                self.assertEqual(page.meta["og:url"], [SITE_URL + url])
                self.assertEqual(page.meta["og:title"], [page.title])
                self.assertEqual(page.meta["og:description"], description)

    def test_wiki_backlink(self):
        home = Page(public_file(""))
        wiki = "https://aldenirfilho.github.io/realmetaverso/wiki/"
        self.assertEqual(home.links.count(wiki), 1)

    def test_relative_links_and_anchors(self):
        for url in PUBLIC_URLS:
            path = public_file(url)
            page = Page(path)
            for href in page.links:
                parts = urlsplit(href)
                if parts.scheme or parts.netloc:
                    continue
                with self.subTest(page=url, href=href):
                    target = path.parent / unquote(parts.path) if parts.path else path
                    target = target.resolve()
                    if target.is_dir():
                        target = target / "index.html"
                    self.assertTrue(target.is_relative_to(DOCS.resolve()))
                    self.assertTrue(target.is_file(), target)
                    if parts.fragment and target.suffix == ".html":
                        self.assertIn(unquote(parts.fragment), Page(target).ids)


if __name__ == "__main__":
    unittest.main()
