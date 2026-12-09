"""tools 전용 설정: 원본 DB(bakerydemodb) 대신 .work/<이름>.sqlite3 복사본을 쓴다.

tools/workdb.py 가 WORKDB_NAME 환경 변수와 함께 이 모듈을 고른다. 직접 쓰지 않는다.
"""
import os

from bakerydemo.settings.dev import *  # noqa: F401,F403
from bakerydemo.settings.dev import BASE_DIR

WORKDB_PATH = os.path.join(BASE_DIR, ".work", os.environ.get("WORKDB_NAME", "new") + ".sqlite3")

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": WORKDB_PATH,
    }
}
