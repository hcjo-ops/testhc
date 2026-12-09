from .base import SiteTestCase

MENU = ["/breads/", "/locations/", "/blog/", "/gallery/", "/contact-us/", "/about/"]


class MenuTests(SiteTestCase):
    # 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다
    def test_top_menu_links_in_order(self):
        html = self.page("/")
        nav = html[html.index('id="main-navigation"'):html.index("</nav>", html.index('id="main-navigation"'))]
        self.assertEqual(self.links(nav, r"/[a-z-]+/"), MENU)

    # 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다
    def test_logo_goes_home_and_every_screen_opens(self):
        html = self.page("/breads/")
        self.assertIn('<a href="/" class="logo">The Wagtail Bakery</a>', html)
        for path in MENU:
            listing = self.page(path)
            for link in set(self.links(listing, r"/(?:breads|locations|blog)/[a-z0-9-]+/")):
                self.page(link)

    # 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다
    def test_mobile_menu_button_and_scripts(self):
        html = self.page("/")
        self.assertIn('class="navbar-toggle collapsed" data-toggle="collapse" data-target="#main-navigation"', html)
        self.assertIn('class="collapse navbar-collapse" id="main-navigation"', html)
        for static in ["/static/js/jquery-1.12.4.min.js", "/static/js/bootstrap.min.js", "/static/css/bootstrap.min.css"]:
            self.assertIn(static, html)

    # 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다
    def test_screens_same_as_before(self):
        for path in ["/", "/gallery/", "/about/"]:
            self.assertSameAsSaved(path)
