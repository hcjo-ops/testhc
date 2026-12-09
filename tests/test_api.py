import json

from .base import SiteTestCase

API = ["/api/v2/pages/", "/api/v2/pages/?type=breads.BreadPage&fields=*", "/api/v2/pages/?offset=20", "/api/v2/pages/3/", "/api/v2/images/"]


class ApiTests(SiteTestCase):
    # 외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다
    def test_names_and_values_same_as_before(self):
        for path in API:
            self.assertSameAsSaved(path)

    # 외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다
    def test_shape(self):
        data = json.loads(self.page("/api/v2/pages/"))
        self.assertEqual(sorted(data), ["items", "meta"])
        self.assertEqual(data["meta"], {"total_count": 30})
        self.assertEqual(sorted(data["items"][0]), ["id", "meta", "title"])
        self.assertEqual(sorted(data["items"][0]["meta"]), ["detail_url", "first_published_at", "html_url", "locale", "slug", "type"])
        self.assertEqual(json.loads(self.page("/api/v2/pages/?type=breads.BreadPage"))["meta"]["total_count"], 11)
