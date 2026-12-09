"""기능 테스트 공통 도구. 기대값은 올리기 전 사이트의 저장본(harness/expected/site)이다."""
import os
import re

from django.test import TestCase

from tools import compare

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "harness", "expected", "site")
BASE = "http://testserver"


class SiteTestCase(TestCase):
    maxDiff = None

    def page(self, path, status=200):
        response = self.client.get(path, follow=True)
        self.assertEqual(response.status_code, status, f"{path} → {response.status_code}")
        return response.content.decode()

    def normalized(self, path):
        response = self.client.get(path)
        return compare.normalize(path, response.status_code, response.get("Content-Type", ""), response.content.decode(), BASE)

    def saved(self, path):
        with open(os.path.join(SITE, compare.filename(path)), encoding="utf-8") as f:
            return f.read()

    def assertSameAsSaved(self, path):
        self.assertEqual(self.normalized(path), self.saved(path), f"{path} 가 올리기 전 저장본과 다르다")

    def links(self, html, pattern):
        return re.findall(r'href="(%s)"' % pattern, html)
