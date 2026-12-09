"""작업용 DB 복사본 도구 (R5). 원본 bakerydemodb 는 읽기만 하고 절대 쓰지 않는다.

    python tools/workdb.py reset [--name 이름]          원본을 .work/<이름>.sqlite3 로 복사한다(있으면 덮어쓴다)
    python tools/workdb.py counts [--name 이름 | --original]   페이지 · 이미지 · 문서 · 문의 제출 수
    python tools/workdb.py [--name 이름] <manage.py 명령 …>    그 복사본으로 Django 명령을 돌린다
        예) migrate · showmigrations · runserver 8041

--name 의 기본값은 new 다. 옛 판 서버를 복사본으로 띄울 때는 --name old 처럼 다른 이름을 쓴다.
Django 명령은 이 스크립트를 부른 Python(가상환경)의 판으로 돈다.
"""
import os
import shutil
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIGINAL = os.path.join(ROOT, "bakerydemodb")
WORK_DIR = os.path.join(ROOT, ".work")

COUNTS = [
    ("페이지", "SELECT count(*) FROM wagtailcore_page"),
    ("live 페이지", "SELECT count(*) FROM wagtailcore_page WHERE live = 1"),
    ("이미지", "SELECT count(*) FROM wagtailimages_image"),
    ("문서", "SELECT count(*) FROM wagtaildocs_document"),
    ("문의 제출", "SELECT count(*) FROM wagtailforms_formsubmission"),
]


def work_path(name):
    if not name or any(c in name for c in "/\\:.") or name.lower() == "bakerydemodb":
        sys.exit(f"[오류] 복사본 이름이 올바르지 않다: {name!r}")
    path = os.path.join(WORK_DIR, name + ".sqlite3")
    if os.path.abspath(path) == os.path.abspath(ORIGINAL):
        sys.exit("[오류] 원본 DB 를 복사본으로 쓸 수 없다")
    return path


def reset(name):
    if not os.path.isfile(ORIGINAL):
        sys.exit(f"[오류] 원본 DB 가 없다: {ORIGINAL}")
    os.makedirs(WORK_DIR, exist_ok=True)
    dest = work_path(name)
    shutil.copyfile(ORIGINAL, dest)
    print(f"[복사] {ORIGINAL} → {dest}")


def counts(path, label):
    if not os.path.isfile(path):
        sys.exit(f"[오류] DB 가 없다: {path} (먼저 reset)")
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    print(f"[수] {label}: {path}")
    for title, sql in COUNTS:
        try:
            value = con.execute(sql).fetchone()[0]
        except sqlite3.Error as exc:
            value = f"읽지 못함({exc})"
        print(f"  {title}: {value}")
    con.close()


def django(name, argv):
    path = work_path(name)
    if not os.path.isfile(path):
        sys.exit(f"[오류] 복사본이 없다: {path} (먼저 `python tools/workdb.py reset --name {name}`)")
    sys.path.insert(0, ROOT)
    os.environ["DJANGO_SETTINGS_MODULE"] = "tools.work_settings"
    os.environ["WORKDB_NAME"] = name
    from django.core.management import execute_from_command_line

    from tools import work_settings

    if os.path.abspath(work_settings.WORKDB_PATH) == os.path.abspath(ORIGINAL):
        sys.exit("[오류] 설정이 원본 DB 를 가리킨다")
    print(f"[DB] {work_settings.WORKDB_PATH}", flush=True)
    execute_from_command_line(["manage.py", *argv])


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        except AttributeError:
            pass
    args = sys.argv[1:]
    name, original = "new", False
    rest = []
    i = 0
    while i < len(args):
        # reset · counts 는 옵션을 어디에 두어도 읽는다. Django 명령은 명령 앞의 옵션만 읽는다.
        own = not rest or rest[0] in ("reset", "counts")
        if own and args[i] == "--name" and i + 1 < len(args):
            name = args[i + 1]
            i += 2
        elif own and args[i] == "--original":
            original = True
            i += 1
        else:
            rest.append(args[i])
            i += 1
    if not rest:
        print(__doc__)
        return 2
    command = rest[0]
    if command == "reset":
        reset(name)
    elif command == "counts":
        if original:
            counts(ORIGINAL, "원본")
        else:
            counts(work_path(name), f"복사본 {name}")
    else:
        django(name, rest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
