import re

from .base import SiteTestCase

BREADS = [("Bolani", "Afghanistan", "Flatbread"), ("Black bread", "Scandinavia", "Rye bread"),
          ("Bazin", "Libya", "Unleavened bread"), ("Bammy", "Jamaica", "Flatbread"),
          ("Baguette", "France", "Yeast bread"), ("Bagel", "Polish/Ashkenazi Jewish", "Yeast bread"),
          ("Arepa", "South America (Northern)", "Cornbread")]


class BreadTests(SiteTestCase):
    # 빵: 빵마다 원산지와 종류가 보인다
    def test_list_shows_origin_and_type(self):
        html = self.page("/breads/")
        self.assertEqual(len(re.findall(r'class="[^"]*bread-list-item', html)), 11)
        text = " ".join(re.sub(r"<[^>]+>", " ", html).split())
        for title, origin, kind in BREADS:
            self.assertIn(f"{title} Origin {origin} Type {kind}", text)

    # 빵: 빵마다 원산지와 종류가 보인다
    def test_detail_shows_origin_and_type(self):
        text = " ".join(re.sub(r"<[^>]+>", " ", self.page("/breads/bagel/")).split())
        self.assertIn("Polish/Ashkenazi Jewish", text)
        self.assertIn("Yeast bread", text)

    # 빵: 빵마다 원산지와 종류가 보인다
    def test_screens_same_as_before(self):
        for path in ["/breads/", "/breads/bagel/"]:
            self.assertSameAsSaved(path)
