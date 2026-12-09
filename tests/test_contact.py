import sqlite3

from django.conf import settings
from django.db import connection

from .base import SiteTestCase

DATA = {"subject": "Hello", "your_name": "Tester", "your_email": "tester@example.com", "purpose": "Feedback", "body": "Nice bread"}


def submissions():
    with connection.cursor() as cursor:
        cursor.execute("SELECT count(*) FROM wagtailforms_formsubmission")
        return cursor.fetchone()[0]


class ContactTests(SiteTestCase):
    # 문의: 문의를 보내면 감사 화면이 뜬다
    def test_form_fields(self):
        html = self.page("/contact-us/")
        for name in DATA:
            self.assertIn(f'name="{name}"', html)
        for option in ["Comment", "Question", "Feedback"]:
            self.assertIn(f'<option value="{option}">', html)
        self.assertSameAsSaved("/contact-us/")

    # 문의: 문의를 보내면 감사 화면이 뜬다
    def test_submit_shows_thanks_and_saves(self):
        before = submissions()
        response = self.client.post("/contact-us/", DATA)
        self.assertEqual(response.status_code, 200)
        html = response.content.decode()
        self.assertIn("Thanks!", html)
        self.assertIn("We&#x27;ve received your message and will get back to you shortly.", html.replace("We've", "We&#x27;ve"))
        self.assertEqual(submissions(), before + 1)

    # 문의: 문의를 보내면 감사 화면이 뜬다
    def test_invalid_email_does_not_save(self):
        before = submissions()
        response = self.client.post("/contact-us/", dict(DATA, your_email="bad"))
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("Thanks!", response.content.decode())
        self.assertEqual(submissions(), before)
