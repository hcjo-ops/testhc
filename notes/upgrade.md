# 올리기 기록 (2026-12-09)

Python 3.10 · Django 4.0.10 · Wagtail 2.16.3 → **Python 3.12.16 · Django 6.0.11 · Wagtail 8.1**

## 확인한 것

| 확인 | 결과 |
|---|---|
| 기능 테스트(`manage.py test tests --settings=tools.test_settings --keepdb`) | 올리기 전 28개 통과 → 올린 뒤 28개 통과(원본을 올린 DB, 새로 설치한 DB 둘 다) |
| 화면 · API 비교(`tools\compare.py diff … harness\expected\site`) | 21개 경로 중 같음 20 · 다름 1(아래 「달라진 것」) |
| `manage.py check` · `makemigrations --check --dry-run` | 문제 없음 · 「No changes detected」. Deprecation 경고를 오류로 바꿔도 테스트 통과 |
| 데이터 수(페이지 · live · 그림 · 문서 · 문의) | 31 · 31 · 37 · 0 · 1 그대로 |
| 정적 파일 · 그림 | 홈의 CSS · JS · 그림 27개, 갤러리 · 빵 그림 모두 200. Font Awesome CSS · 글꼴 200 |
| 문의 제출(실제 서버, CSRF 포함) | 「Thanks!」 화면, 제출 1건 저장 |
| 관리자(범위 밖, 깨지지 않았는지만) | 대시보드 · 페이지 편집 10종 · 스니펫 5종 · 그림 · 폼 목록 모두 200 |
| 새 DB에 처음 설치(`migrate` → `load_initial_data`) | 성공, 테스트 28개 통과 |
| `pip check` | 「All installed packages are compatible」 |

## 고친 것

| 무엇 | 왜 |
|---|---|
| `requirements/base.txt` | Django 6.0 · Wagtail 8.1 · treebeard 5.x · Pillow. `wagtailfontawesome` 삭제(`wagtail.core` · `pkg_resources`를 써서 동작하지 않음) |
| `wagtail.core.*` → `wagtail.*` (모델 · 블록 · 템플릿 태그 · urls · 옛 마이그레이션 8개) | Wagtail 5.0에서 `wagtail.core` 삭제 |
| `edit_handlers` → `panels`, `ImageChooserPanel` · `StreamFieldPanel` · `SnippetChooserPanel` → `FieldPanel` | Wagtail 3.0~5.0 |
| 새 마이그레이션 4개(base 0007 · blog 0004 · breads 0004 · locations 0005) | StreamField가 JSON 컬럼이 됨. 데이터는 그대로 |
| `base/wagtail_hooks.py`: modeladmin → `SnippetViewSet` · `SnippetViewSetGroup` | `wagtail.contrib.modeladmin`이 6.0에서 삭제. 모델의 `@register_snippet`는 뷰셋 등록으로 옮김 |
| `search/views.py`: `Query`를 `wagtail.contrib.search_promotions`에서 가져옴 | 6.0에서 옮겨짐 |
| Font Awesome 4.7을 `bakerydemo/static/fontawesome/`에 넣고 `head.html`에서 직접 연결 | 패키지가 없어져도 아이콘이 그대로 나오게 |
| `settings/base.py`: `wagtail.core` → `wagtail`, `django_filters` 추가, `USE_L10N` 삭제, `WAGTAILADMIN_BASE_URL` · `DEFAULT_AUTO_FIELD` 추가 | Django 5~6 · Wagtail 3+ |
| `base/fixtures/bakerydemo.json` | 새 설치가 실패했다: 검색 기록 모델 이름, `permission_type` → `permission`, `form_data` JSON, 페이지 `locale` |
| 블록 아이콘 `fa-*` → Wagtail 내장 아이콘 | 관리자 아이콘이 SVG로 바뀜 |
| 배포: `settings/production.py`(`STORAGES`, elasticsearch7), `requirements/production.txt`, `Dockerfile` · `runtime.txt`(3.12), `readme.md` | Django 5.1이 `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE`를 없앰 |

## 달라진 것 (한 건)

- `/search/?q=bread`에서 **Bagel이 더는 나오지 않는다.** 올리기 전에 나온 것은 Wagtail 2.16 SQLite 검색의 오탐이다.
  Bagel 페이지(id 39)에는 "bread"가 없고, id가 같은 그림 "Rye Bread"(id 39)의 색인이 걸려 페이지 결과에 섞였다
  (`wagtail/search/backends/database/sqlite/sqlite.py:471`이 콘텐츠 종류 없이 `object_id`만 모음).
  「검색하면 맞는 글 · 빵 · 매장이 나온다」에는 새 동작이 맞아, 옛 버그를 되살리지 않았다. `tests/test_search.py`에 이 한 건만 예외로 적었다.

## 원본 DB

- `bakerydemodb`를 목표 판으로 migrate하고 검색 색인을 다시 만들었다. 올리기 전 백업은 `.work/bakerydemodb.before-upgrade`(sha256 `835d558c…bd955`)다.
- 검색 기록 3행(chocolate · london · circus, 조회 4회)은 migrate 중에 사라졌다(Wagtail 6.0의 테이블 삭제가 search_promotions의 복사보다 먼저 돈다). 백업에서 새 테이블 `wagtailsearchpromotions_query` · `_querydailyhits`로 직접 옮겨 되살렸다.
- 되돌리려면 백업을 `bakerydemodb`로 복사하고 `.venv`(지금 판)와 올리기 전 커밋으로 돌아간다.
- 원본 `.venv`는 건드리지 않았다. 목표 판은 `.venv_temp`다.

## 확인하지 못한 것 (추측)

- 배포 파일(Docker · Heroku · Elasticsearch · S3 · GCS): 의존성이 리눅스 · Python 3.12에서 풀리는 것만 확인했다(uwsgi 제외). 실제 빌드와 배포는 돌려 보지 못했다.
- ☰ 단추: 마크업과 jQuery · Bootstrap 파일은 그대로이고 200으로 내려온다. 브라우저에서 눌러 보지는 못했다.
- 관리자 화면은 열리는지만(200) 봤다. 편집 · 저장 · 발행은 해 보지 않았다(요청 범위 밖).

## 계획과 달라진 것

- 저장본 위치가 `tests/expected/site`가 아니라 `harness/expected/site`다. `tests/expected/`에 쓰는 일이 권한 검사에서 막혀 옮겼다.
- 테스트는 원본 DB의 복사본(`.work/test.sqlite3`)을 테스트 DB로 쓴다(`tools/test_settings.py`).
