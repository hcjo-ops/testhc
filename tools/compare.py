"""원본과 새 판 비교 도구 (R4). 표준 라이브러리만 쓰므로 어느 가상환경의 Python으로 돌려도 된다.

    python tools/compare.py snapshot <서버 주소> <저장 폴더>   서버의 화면 · API 를 정리해 저장한다
    python tools/compare.py diff <서버 주소> <저장 폴더>       서버의 지금 출력을 저장본과 비교한다(다르면 종료 코드 1)
        예) python tools/compare.py diff http://127.0.0.1:8041 tests/expected/site

- GET 만 보낸다. 다만 검색 화면은 GET 에도 검색 기록을 DB 에 쓴다. 서버는 원본 DB 가 아니라
  tools/workdb.py 의 복사본으로 띄운다.
- 화면은 HTML 그대로가 아니라 「제목 · 보이는 글자 · 링크 주소」로 비교한다. 그림 주소(렌디션) · CSRF 값 ·
  CSS 클래스처럼 판마다 달라도 기능이 같은 것은 보지 않는다.
- 매장의 영업 상태 문구는 지금 시각으로 바뀌므로 「currently <상태>」로 가린다. 문구가 있는지는 본다.
- API 응답은 JSON 전체를 비교한다. 서버 주소만 {BASE} 로 바꾼다.
"""
import difflib
import html
import json
import os
import re
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser

# 지킬 기능(notes/request.md)을 보는 경로. 문의 제출(POST)은 쓰기라 여기서 보지 않는다(테스트가 본다).
PATHS = [
    "/",
    "/breads/",
    "/breads/bagel/",
    "/locations/",
    "/locations/london/",
    "/locations/reykjavik/",
    "/blog/",
    "/blog/wild-yeast/",
    "/blog/tags/yeast/",
    "/gallery/",
    "/about/",
    "/contact-us/",
    "/search/?q=bread",
    "/search/?q=chocolate",
    "/search/?q=yeast",
    "/search/?q=zzzz",
    "/api/v2/pages/",
    "/api/v2/pages/?type=breads.BreadPage&fields=*",
    "/api/v2/pages/?offset=20",
    "/api/v2/pages/3/",
    "/api/v2/images/",
]

STATUS_FILE = "_status.json"


class _Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.title = []
        self.in_title = False
        self.text = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self.skip += 1
        elif tag == "title":
            self.in_title = True
        elif tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.links.append(href)

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript") and self.skip:
            self.skip -= 1
        elif tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.skip:
            return
        if self.in_title:
            self.title.append(data)
        else:
            self.text.append(data)


def _squash(parts):
    lines = []
    for part in parts:
        for line in part.splitlines():
            line = " ".join(line.split())
            if line:
                lines.append(line)
    return lines


def normalize(path, status, content_type, body, base):
    head = [f"경로: {path}", f"상태: {status}"]
    if "json" in content_type:
        try:
            data = json.loads(body)
        except ValueError:
            return "\n".join(head + ["(JSON 아님)", body]) + "\n"
        text = json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True)
        return "\n".join(head + [text.replace(base, "{BASE}")]) + "\n"
    parser = _Text()
    parser.feed(body)
    text = _squash(parser.text)
    text = [re.sub(r"currently (open|closed)", "currently <상태>", line) for line in text]
    links = [link.replace(base, "{BASE}") for link in parser.links]
    out = head + ["제목: " + " ".join(" ".join(parser.title).split()), "--- 보이는 글자"]
    out += text + ["--- 링크"] + links
    return html.unescape("\n".join(out)) + "\n"


def fetch(base, path):
    try:
        with urllib.request.urlopen(base + path, timeout=30) as resp:
            return resp.status, resp.headers.get("Content-Type", ""), resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.headers.get("Content-Type", ""), exc.read().decode("utf-8", "replace")
    except urllib.error.URLError as exc:
        sys.exit(f"[오류] 서버에 닿지 않는다: {base} ({exc.reason})")


def filename(path):
    name = re.sub(r"[^A-Za-z0-9]+", "_", path).strip("_") or "home"
    return name + ".txt"


def snapshot(base, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    status = {}
    for path in PATHS:
        code, ctype, body = fetch(base, path)
        status[path] = code
        with open(os.path.join(out_dir, filename(path)), "w", encoding="utf-8", newline="\n") as f:
            f.write(normalize(path, code, ctype, body, base))
        print(f"[저장] {code} {path}")
    with open(os.path.join(out_dir, STATUS_FILE), "w", encoding="utf-8", newline="\n") as f:
        json.dump(status, f, ensure_ascii=False, indent=2)
    print(f"[완료] {len(PATHS)}개 경로 → {out_dir}")
    return 0


def diff(base, saved_dir):
    if not os.path.isdir(saved_dir):
        sys.exit(f"[오류] 저장본 폴더가 없다: {saved_dir}")
    same = 0
    changed = []
    for path in PATHS:
        saved_file = os.path.join(saved_dir, filename(path))
        if not os.path.isfile(saved_file):
            print(f"[없음] {path} (저장본에 없다)")
            changed.append(path)
            continue
        with open(saved_file, encoding="utf-8") as f:
            expected = f.read()
        code, ctype, body = fetch(base, path)
        actual = normalize(path, code, ctype, body, base)
        if actual == expected:
            same += 1
            print(f"[같음] {path}")
            continue
        changed.append(path)
        print(f"[다름] {path}")
        lines = list(difflib.unified_diff(expected.splitlines(), actual.splitlines(), "저장본", "지금", n=1, lineterm=""))
        for line in lines[:30]:
            print("    " + line)
        if len(lines) > 30:
            print(f"    … {len(lines) - 30}줄 더")
    print(f"[비교] {len(PATHS)}개 경로 중 같음 {same} · 다름 {len(changed)}")
    return 1 if changed else 0


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        except AttributeError:
            pass
    if len(sys.argv) != 4 or sys.argv[1] not in ("snapshot", "diff"):
        print(__doc__)
        return 2
    base = sys.argv[2].rstrip("/")
    if sys.argv[1] == "snapshot":
        return snapshot(base, sys.argv[3])
    return diff(base, sys.argv[3])


if __name__ == "__main__":
    sys.exit(main())
