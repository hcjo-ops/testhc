import datetime
import re
from unittest import mock

from .base import SiteTestCase


def at(year, month, day, hour):
    fake = mock.Mock(wraps=datetime.datetime)
    fake.now.return_value = datetime.datetime(year, month, day, hour, 0)
    return mock.patch("bakerydemo.locations.models.datetime", fake)


class LocationTests(SiteTestCase):
    # 매장: 영업시간과 영업 상태 문구가 보인다
    def test_opening_hours(self):
        text = " ".join(re.sub(r"<[^>]+>", " ", self.page("/locations/london/")).split())
        self.assertIn("Opening hours MON : 6 a.m. - 8 p.m. TUES : 5 a.m. - 9 p.m. WED : 8 a.m. - 6 p.m. THUR : 7 a.m. - 7 p.m. FRI : Closed SAT : 7 a.m. - 7 p.m.", text)

    # 매장: 영업시간과 영업 상태 문구가 보인다
    def test_status_open_on_monday_morning(self):
        with at(2026, 12, 7, 10):  # 월요일 10시
            self.assertIn("This location is currently open", self.page("/locations/london/"))

    # 매장: 영업시간과 영업 상태 문구가 보인다
    def test_status_closed_on_friday(self):
        with at(2026, 12, 11, 10):  # 금요일 10시(쉬는 날)
            self.assertIn("Sorry, this location is currently closed", self.page("/locations/london/"))

    # 매장: 영업시간과 영업 상태 문구가 보인다
    def test_screens_same_as_before(self):
        self.assertEqual(len(set(self.links(self.page("/locations/"), r"/locations/[a-z-]+/"))), 6)
        for path in ["/locations/", "/locations/london/", "/locations/reykjavik/"]:
            self.assertSameAsSaved(path)
