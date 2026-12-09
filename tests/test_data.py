from django.db import connection

from .base import SiteTestCase

TREE = {"/home/": 1, "/home/breads/": 12, "/home/locations/": 7, "/home/blog/": 7,
        "/home/gallery/": 1, "/home/contact-us/": 1, "/home/about/": 1}


def one(sql, params=()):
    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.fetchone()[0]


class DataTests(SiteTestCase):
    # 데이터: DB의 페이지와 이미지가 그대로다
    def test_counts(self):
        self.assertEqual(one("SELECT count(*) FROM wagtailcore_page"), 31)
        self.assertEqual(one("SELECT count(*) FROM wagtailcore_page WHERE live = 1"), 31)
        self.assertEqual(one("SELECT count(*) FROM wagtailimages_image"), 37)
        self.assertEqual(one("SELECT count(*) FROM wagtaildocs_document"), 0)

    # 데이터: DB의 페이지와 이미지가 그대로다
    def test_page_tree(self):
        self.assertEqual(one("SELECT count(*) FROM wagtailcore_page WHERE url_path = '/home/'"), 1)
        for prefix, count in TREE.items():
            if prefix == "/home/":
                continue
            self.assertEqual(one("SELECT count(*) FROM wagtailcore_page WHERE url_path LIKE %s", [prefix + "%"]), count, prefix)

    # 데이터: DB의 페이지와 이미지가 그대로다
    def test_every_page_has_content_row(self):
        for table, count in [("breads_breadpage", 11), ("locations_locationpage", 6), ("blog_blogpage", 6)]:
            self.assertEqual(one(f"SELECT count(*) FROM {table} WHERE body <> '' AND body IS NOT NULL"), count, table)
