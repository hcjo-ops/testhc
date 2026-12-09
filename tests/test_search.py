import re

from .base import SiteTestCase

# 올리기 전 사이트는 "bread" 검색에 Bagel 을 보여 줬지만, 이는 Wagtail 2.16 SQLite 검색의 오탐이다.
# Bagel 페이지(id 39)에는 "bread" 가 없고, id 가 같은 그림 "Rye Bread"(id 39)의 색인이 걸려
# 페이지 결과에 섞여 나왔다(wagtail/search/backends/database/sqlite/sqlite.py:471 이 콘텐츠 종류 없이
# object_id 만 모은다). Wagtail 8.1 에서는 나오지 않는다. 이 한 건만 저장본과 다르게 본다.
OLD_FALSE_POSITIVE = ["Bread", "Bagel", "/breads/bagel/"]


class SearchTests(SiteTestCase):
    def results(self, query):
        html = self.page("/search/?q=" + query)
        return html, sorted(re.findall(r'<h4>\s*(?:Blog post:|Location:|Bread)\s*<a href="([^"]+)">', html))

    # 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다
    def test_bread(self):
        self.assertEqual(self.results("bread")[1], ["/blog/bread-circuses/", "/blog/icelandic-baking/", "/blog/joy-baking-soda/",
                                                    "/blog/sliced-bread/", "/breads/black-bread/"])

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
        for query in ["chocolate", "yeast", "zzzz"]:
            self.assertSameAsSaved("/search/?q=" + query)
        # "bread": 저장본에서 옛 오탐 한 건(Bagel)만 빼면 같다
        saved = self.saved("/search/?q=bread").splitlines()
        starts = [i for i in range(len(saved)) if saved[i:i + 2] == OLD_FALSE_POSITIVE[:2]]
        self.assertEqual(len(starts), 1)
        del saved[starts[0]:starts[0] + 2]
        saved.remove(OLD_FALSE_POSITIVE[2])
        self.assertEqual(self.normalized("/search/?q=bread").splitlines(), saved)
