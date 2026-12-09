from .base import SiteTestCase

ORDER = ["/blog/icelandic-baking/", "/blog/desserts-benefits/", "/blog/bread-circuses/",
         "/blog/joy-baking-soda/", "/blog/sliced-bread/", "/blog/wild-yeast/"]


def unique(seq):
    return list(dict.fromkeys(seq))


class BlogTests(SiteTestCase):
    def posts(self, path):
        html = self.page(path)
        main = html[html.index("<main"):html.index("</main>")]
        return unique(self.links(main, r"/blog/(?!tags)[a-z0-9-]+/"))

    # 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다
    def test_list_order(self):
        self.assertEqual(self.posts("/blog/"), ORDER)

    # 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다
    def test_tag_keeps_only_tagged_posts(self):
        self.assertEqual(self.posts("/blog/tags/yeast/"), ["/blog/wild-yeast/", "/blog/bread-circuses/", "/blog/joy-baking-soda/"])
        self.assertIn('Viewing all blog posts by <span class="outline">yeast</span>', self.page("/blog/tags/yeast/"))

    # 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다
    def test_post_shows_tag_links(self):
        html = self.page("/blog/wild-yeast/")
        self.assertEqual(sorted(set(self.links(html, r"/blog/tags/[a-z-]+/?"))), ["/blog/tags/fermentation", "/blog/tags/yeast"])

    # 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다
    def test_screens_same_as_before(self):
        for path in ["/blog/", "/blog/wild-yeast/", "/blog/tags/yeast/"]:
            self.assertSameAsSaved(path)
