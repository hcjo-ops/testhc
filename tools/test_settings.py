"""테스트 전용 설정: 원본 DB의 복사본 .work/test.sqlite3 을 테스트 DB로 그대로 쓴다(--keepdb 필수).

    python tools/workdb.py reset --name test
    python tools/workdb.py --name test migrate
    python manage.py test tests --settings=tools.test_settings --keepdb
"""
import os

from bakerydemo.settings.dev import *  # noqa: F401,F403
from bakerydemo.settings.dev import BASE_DIR

_PATH = os.path.join(BASE_DIR, ".work", "test.sqlite3")
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": _PATH,
        "TEST": {"NAME": _PATH},
    }
}
DEBUG = False
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
