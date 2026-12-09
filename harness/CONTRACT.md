# 판 올리기 검증 기준 — 목표 · 유지할 기능 · 완료 기준 · 변경 범위

- 검증 기준 = 판을 올리기 전후에 바뀌면 안 되는 기능(회귀 테스트)과, 「됐다」고 볼 조건, 고쳐도 되는 파일의 목록이다.
- 요청: `notes/request.md` · 체크리스트와 지금 값: `notes/keep.md` · 풀 문제: `notes/problems.md` · 근거: `notes/gap.md`
- 테스트가 「맞다」고 볼 값은 **지금 사이트(올리기 전 `.venv`)가 실제로 내는 값**이다. 업무 규칙으로 계산하지 않고, 새 판의 동작으로 바꾸지 않는다.
- 표의 번호(K1 · D1 …)는 「기능 한 줄 → 테스트(`tests/test_<기능>.py`) → 검사 출력」을 잇는 고리다. 사람은 기능 이름으로 읽는다.

| 이 문서의 절 | 채우는 때 | 채우는 사람 |
|---|---|---|
| 목표 · 변경 범위 | 올리기 전(지금) | Claude가 쓰고 내가 승인 |
| 유지할 기능 표의 비어 있는 칸(「테스트가 채움」) | 기능 중심 테스트(`/feature-tests`) | Claude(내가 쓰기 확인 창에서 확인) |
| 완료 기준의 베이스라인 값(테스트 수 · DB 해시) | 베이스라인 커밋 직전 | Claude가 재서 채우고 내가 승인 |

## 목표

| 구성 | 지금 | 목표 | 확인 |
|---|---|---|---|
| Python | 3.10.22 | 3.12.x | 완료 기준 D1 |
| Django | 4.0.10 | 6.0.x | D1 |
| Wagtail | 2.16.3 | 8.1.x | D1 |

- 방법: 목표 판으로 한 번에 올린다(CLAUDE.md 「공통 규칙」). 막히면 베이스라인으로 돌아와 판을 나눠 올린다(`notes/problems.md` P11).
- 범위: 유저 화면과 외부 연동 API. 관리 화면(`/admin/` · `/django-admin/`)은 범위 밖이다. 다만 관리 화면 코드가 앱 시작을 막으면 고친다(P4).

## 유지할 기능 (회귀 테스트: 올리기 전후 모두 통과)

값 칸의 「1단계 확인」은 2026-12-09에 지금 사이트를 띄워 실제로 본 값이다. 「테스트가 채움」 칸은 `/feature-tests`가 지금 코드에서 읽어 채운다(지금 값을 모르는 칸이다. 추측해서 채우지 않는다).

| 번호 | 유지할 기능 (`notes/request.md`의 말) | 테스트 파일 | 기대값 (지금 사이트가 낸 값) | 값의 출처 |
|---|---|---|---|---|
| K1 | 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다 | `tests/test_menu.py` | 위 메뉴 링크 6개: Breads `/breads/` · Locations `/locations/` · Blog `/blog/` · Gallery `/gallery/` · Contact Us `/contact-us/` · About `/about/`. 로고 「The Wagtail Bakery」 → `/`. 빵 11 · 매장 6 · 블로그 6의 상세가 모두 200. ☰ 단추 `button.navbar-toggle[data-toggle=collapse][data-target="#main-navigation"]`가 있다 | 1단계 확인. ☰가 실제로 열리고 닫히는지는 브라우저로 사람이 본다(D6) |
| K2 | 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다 | `tests/test_blog.py` | `/blog/` 순서: 테스트가 채움(DB의 `date_published` 내림차순은 icelandic-baking · desserts-benefits · bread-circuses · joy-baking-soda · sliced-bread · wild-yeast — 화면 순서와 같은지 확인). `/blog/tags/yeast/` → 3개(bread-circuses · joy-baking-soda · wild-yeast), 순서는 테스트가 채움. 「Viewing all blog posts by yeast」 | 1단계 확인(글 수 · 태그) · DB 확인(날짜) |
| K3 | 빵: 빵마다 원산지와 종류가 보인다 | `tests/test_breads.py` | `/breads/` 11개, 빵마다 「Origin」 · 「Type」 값: 테스트가 채움. 빵 상세(예: `/breads/bagel/`)에도 같은 값 | 템플릿 확인(`breads_index_page.html:27-31` · `bread_page.html:32-41`) |
| K4 | 매장: 영업시간과 영업 상태 문구가 보인다 | `tests/test_locations.py` | `/locations/` 6곳. 매장 상세에 「Opening hours」와 요일별 시간(쉬는 날 「Closed」): 테스트가 채움. 상태 문구는 **시각을 고정해** 「This location is currently open」 또는 「Sorry, this location is currently closed」 | 1단계 확인(6곳) · 템플릿 확인(`location_page.html:22-26`) |
| K5 | 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다 | `tests/test_search.py` | `bread` → 6건(bagel · black-bread · bread-circuses · icelandic-baking · joy-baking-soda · sliced-bread) · `chocolate` → 7건(매장 6곳 + desserts-benefits) · `yeast` → 1건(wild-yeast) · `zzzz` → 「No results found」 · 검색어 없음 → 「You didn’t search for anything!」. 결과마다 종류(Blog post: · Location: · Bread)와 링크 | 1단계 확인 |
| K6 | 문의: 문의를 보내면 감사 화면이 뜬다 | `tests/test_contact.py` | 필드 subject · your_name · your_email · purpose(Comment · Question · Feedback) · body. 정상 제출 → 「Thanks! We've received your message and will get back to you shortly.」, 제출 1건 늘어남 | 1단계 확인(복사본 DB) |
| K7 | 외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다 | `tests/test_api.py` | `meta.total_count` 30 · 항목 키 `id` · `meta` · `title` · `?type=breads.BreadPage` 11개 · 상세 `meta` 키 `type` · `detail_url` · `html_url` · `slug` · `show_in_menus` · `seo_title` · `search_description` · `first_published_at` · `alias_of` · `parent` · `locale`. **값 전체는 `tests/expected/site/`의 저장본** | 1단계 확인 · 저장본(기대값 저장 명령) |
| K8 | 데이터: DB의 페이지와 이미지가 그대로다 | `tests/test_data.py` | 페이지 31(live 31) · 이미지 37 · 문서 0 · 페이지 트리(경로와 종류, `notes/keep.md` D7) | `tools\workdb.py counts --original` 출력 |

## 완료 기준 — 아래가 모두 참이면 끝

명령은 CLAUDE.md 「검사 명령」의 것이다. 「통과로 볼 출력」은 출력의 줄 그대로 확인한다.

| 번호 | 완료 조건 | 확인 명령 | 통과로 볼 출력 |
|---|---|---|---|
| D1 | 목표 판이 깔렸고 의존성이 맞는다 | `py -3.12 ..\setup\kituv.py pip list -p .venv_temp` · `… pip check -p .venv_temp` | python 3.12.x · django 6.0.x · wagtail 8.1.x · 「All installed packages are compatible」 |
| D2 | 유지할 기능 테스트가 모두 통과한다 | `manage.py test tests` | 「Ran N tests」에서 **N이 베이스라인의 테스트 수(____개, 베이스라인 때 채움) 이상** · 「OK」 · `skipped` · `expected failures`가 없음. 「Ran 0 tests … OK」는 통과가 아니다 |
| D3 | 화면과 API가 원본과 같다 | 목표 판으로 복사본 서버(8041)를 띄우고 `tools\compare.py diff http://127.0.0.1:8041 tests\expected\site` | 「[비교] 21개 경로 중 같음 21 · 다름 0」 |
| D4 | DB 데이터가 그대로다 | `tools\workdb.py reset --name new` → `tools\workdb.py --name new migrate` → `tools\workdb.py counts --name new` · `tools\workdb.py --name new showmigrations` | 페이지 31 · live 페이지 31 · 이미지 37 · 문서 0 · 문의 제출 1 · `showmigrations`에 `[ ]` 없음 |
| D5 | 앱 점검이 깨끗하다 | `manage.py check` · `manage.py makemigrations --check --dry-run` | 「System check identified no issues」 · 「No changes detected」 |
| D6 | ☰ 메뉴가 열리고 닫힌다 | 사람이 브라우저를 좁게 해서 8041 서버를 본다 | ☰를 누르면 메뉴가 열리고 다시 누르면 닫힌다(원본 8040과 같게) |
| D7 | 원본을 지켰다 | `py -3.12 ..\setup\kituv.py pip list -p .venv` · `git hash-object bakerydemodb`(또는 `certutil -hashfile bakerydemodb SHA256`) | `.venv`가 38개 · django 4.0.10 · wagtail 2.16.3 그대로 · `bakerydemodb` 해시가 베이스라인 값(____, 베이스라인 때 채움)과 같음 |
| D8 | 베이스라인 뒤로 테스트 · 기대값 · 검증 기준이 그대로다 | `git diff --stat baseline -- tests harness/CONTRACT.md` | 출력 없음 |
| D9 | 기준점과 올린 결과가 커밋됐다 | `git log --oneline --decorate` · `git status --short` | `baseline` 태그가 달린 커밋과 그 뒤의 올린 커밋이 있고, `git status`가 비어 있음 |

## 변경 범위

### 고칠 파일 — `notes/problems.md`에 근거가 있는 파일만

| 파일 | 문제 | 무엇을 |
|---|---|---|
| `requirements/base.txt` | P1 · P2 · P5 · P6 · P12 | 목표 판과 그에 맞는 범위로 바꾸고, wagtailfontawesome을 뺀다 |
| `bakerydemo/settings/base.py` | P3 · P4 · P5 · P6 · P9 | `INSTALLED_APPS`의 `wagtail.core` · `wagtail.contrib.modeladmin` · `wagtailfontawesome` · `debug_toolbar`, 미들웨어, 검색 설정 `INDEX` |
| `bakerydemo/urls.py` | P3 · P6 | `wagtail.core` import, debug-toolbar 경로 |
| `bakerydemo/base/models.py` · `bakerydemo/base/blocks.py` | P3 · P4 · P7 | 옛 경로 · 패널 · StreamField |
| `bakerydemo/blog/models.py` · `bakerydemo/breads/models.py` · `bakerydemo/locations/models.py` | P3 · P4 · P7 | 옛 경로 · 패널 · StreamField |
| `bakerydemo/search/views.py` | P3 · P8 | 옛 경로 · `Query` |
| `bakerydemo/base/templatetags/navigation_tags.py` | P3 | 옛 경로 |
| `bakerydemo/base/management/commands/load_initial_data.py` | P3 | 옛 경로 |
| `bakerydemo/base/wagtail_hooks.py` | P4 | ModelAdmin |
| `bakerydemo/templates/includes/head.html` | P5 | Font Awesome 불러오기 |
| `bakerydemo/base/migrations/0001_initial.py` · `0002_auto_20170329_0055.py`, `bakerydemo/blog/migrations/0001_initial.py` · `0003_auto_20170329_0055.py`, `bakerydemo/breads/migrations/0001_initial.py` · `0003_auto_20170329_0055.py`, `bakerydemo/locations/migrations/0001_initial.py` · `0003_auto_20170329_0055.py` | P3 | 옛 경로(`wagtail.core`)만 |
| `bakerydemo/{base,blog,breads,locations}/migrations/`의 **새** 마이그레이션 파일 | P7 | StreamField 변경. 기존 마이그레이션 내용은 바꾸지 않는다 |
| (추측) Font Awesome 대체 CSS를 둘 static 파일 | P5 | 대체 방법은 사람이 정한다. 정하면 이 줄을 파일 경로로 바꾼다 |

### 고치지 않을 파일

| 파일 · 폴더 | 이유 |
|---|---|
| `tests/` · `tests/expected/` · 이 문서(`harness/CONTRACT.md`) | 베이스라인 뒤로 고치지 않는다(CLAUDE.md 「공통 규칙」 · 「이름 규칙」) |
| `notes/request.md` · `tools/` | 기능의 정의와 검사 도구다 |
| `bakerydemodb` | 원본 DB. migrate · 검색 · 문의는 `.work/` 복사본에서 한다 |
| `.venv/` | 원본 가상환경. 목표 판은 `.venv_temp`에 깐다 |
| `bakerydemo/base/fixtures/` · `bakerydemo/media/` | 원본 데이터와 그림 |
| `bakerydemo/static/`(jQuery · bootstrap.js 포함) · 위에 적지 않은 템플릿 | 판 올리기와 무관하다(`notes/gap.md` G31 — 따로 풀 과제) |
| `bakerydemo/settings/dev.py` · `bakerydemo/settings/production.py` · `requirements/production.txt` | 막지 않고 체크리스트에 영향이 없다(G13 · G25) |
| `Dockerfile` · `docker-compose.yml` · `docker-entrypoint.sh` · `Procfile` · `Vagrantfile` · `vagrant/` · `app.json` · `.travis.yml` · `.gitpod.yml` · `.gitpod.dockerfile` · `runtime.txt` · `requirements.txt` · `setup.cfg` · `stellar.yaml` | 배포 · 개발 셋업 파일. 이번 범위 밖 |
| `.gitignore` · `.gitattributes` · `../setup/` | 키트 셋업이 만든 규칙과 도구 |

## 하지 말 것

- 베이스라인 커밋(`baseline` 태그) 뒤 `tests/` · `tests/expected/` · 이 문서 · `tools/` 수정
- 원본 `bakerydemodb`에 migrate하거나 쓰기, 원본 `.venv`에 설치하거나 지우거나 다시 만들기(목표 판은 `.venv_temp`)
- 「고칠 파일」 밖의 앱 코드 수정(필요하면 멈추고 사람에게 묻는다)
