import re

from .base import SiteTestCase


class SearchTests(SiteTestCase):
    def results(self, query):
        html = self.page("/search/?q=" + query)
        return html, sorted(re.findall(r'<h4>\s*(?:Blog post:|Location:|Bread)\s*<a href="([^"]+)">', html))

    # 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다
    def test_bread(self):
        self.assertEqual(self.results("bread")[1], ["/blog/bread-circuses/", "/blog/icelandic-baking/", "/blog/joy-baking-soda/",
                                                    "/blog/sliced-bread/", "/breads/bagel/", "/breads/black-bread/"])

    # 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다
    def test_chocolate_finds_locations_and_post(self):
        found = self.results("chocolate")[1]
        self.assertEqual(len(found), 7)
        self.assertEqual(len([u for u in found if u.startswith("/locations/")]), 6)
        self.assertIn("/blog/desserts-benefits/", found)

    # 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다
    def test_yeast_and_no_result(self):
        self.assertEqual(self.results("yeast")[1], ["/blog/wild-yeast/"])
        self.assertIn("No results found", self.results("zzzz")[0])
        self.assertIn("You didn’t search for anything!", self.page("/search/"))

    # 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다
    def test_search_form_in_header(self):
        self.assertIn('<form action="/search" method="get"', self.page("/"))
        self.assertIn("Search results", self.page("/search?q=bread"))

    # 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다
    def test_screens_same_as_before(self):
        for query in ["bread", "chocolate", "yeast", "zzzz"]:
            self.assertSameAsSaved("/search/?q=" + query)
