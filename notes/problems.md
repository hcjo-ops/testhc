# 문제 기록 — 초안

`notes/gap.md`의 차이 분석을 문제로 묶은 초안이다. 무엇을 올릴지는 사람이 고른다.

- 올린 기준: gap.md에서 **막음**(목표 판이 설치되지 않거나 앱이 뜨지 않는다)인 줄과, **체크리스트 기능**(`notes/request.md`)을 깨뜨릴 수 있는 줄
- 근거 칸의 `G#`은 `notes/gap.md`의 줄 번호다. 공식 문서 URL은 gap.md에 있다.
- 확인 방법의 명령은 Windows PowerShell 표기이고, `bakerydemo` 폴더에서 친다. `.\.venv\Scripts\python.exe`는 목표 판을 깐 가상환경의 Python이다.
- 직접 확인하지 못한 것은 「추측」이라고 적었다.

## 한눈에 보기

| # | 문제 | 판정 | 깨지는 체크리스트 기능 | 함께 풀 문제 |
|---|---|---|---|---|
| P1 | Python · Django · Wagtail 판이 서로 묶여 하나만 올릴 수 없다 | 막음 | 전체 | P2 · P11 |
| P2 | Wagtail 8.1이 묶는 패키지 범위가 Django 6과 어긋난다(taggit · treebeard) | 막음 | 블로그 · 메뉴 · 매장 · API | P1 |
| P3 | 옛 경로 `wagtail.core`를 앱 코드와 마이그레이션이 쓴다 | 막음 | 전체 · 데이터 | P4 · P5 · P7 · P11 |
| P4 | 관리 화면용 API(패널 · ModelAdmin)가 모델과 hooks 맨 위에서 import된다 | 막음 | 전체 | P3 |
| P5 | 모든 화면이 쓰는 Font Awesome 패키지가 새 판에서 깨진다 | 막음 | 전체 · 메뉴 | P3 |
| P6 | debug-toolbar가 Django 6을 지원하지 않는 판으로 묶여 있다 | 막음 | 전체 | P1 |
| P7 | StreamField 본문을 JSONField로 바꿔야 한다 | 막음 · 위험 | 블로그 · 빵 · 매장 본문 · 데이터 | P3 · P11 |
| P8 | 검색 기록(`Query`)이 다른 앱으로 옮겨졌다 | 막음 | 전체 · 검색 | P9 · P11 |
| P9 | 검색이 새 라이브러리(modelsearch)로 바뀌어 결과가 달라질 수 있다 | 위험 | 검색 | P8 |
| P10 | 외부 연동 API의 내부(DRF 3.18 · 사이트 결정)가 바뀐다 | 위험 | API | P1 · P2 |
| P11 | 목표 판으로 한 번에 migrate하면 마이그레이션 순서 문제가 생길 수 있다 | 위험 | 데이터 | P1 · P3 · P7 · P8 |
| P12 | Pillow 9.5는 Python 3.12에서 지원 밖이다 | 위험 | 데이터(이미지) · 모든 화면의 그림 | P1 |
| P13 | 블로그 태그 화면의 순서가 기본 정렬에 기댄다 | 위험(낮음) | 블로그 | — |
| P14 | 문의 제출 데이터와 메일 보내기 경로가 바뀐다 | 위험(낮음) | 문의 | P11 |

---

## P1. Python · Django · Wagtail 판이 서로 묶여 하나만 올릴 수 없다

- **판정:** 막음 · **기능:** 전체
- **근거:** G1 · G2 · G3 · G10
  - Wagtail 8.1은 `requires_python >=3.11` · `Django>=5.2`를 요구한다. 지원 표는 Django 5.2 · 6.0 · 6.1이다.
  - Django 6.0은 Python 3.12 이상이다.
  - 지금 Wagtail 2.16은 Django 3.2 · 4.0과 Python 3.7–3.10만 지원한다.
  - `requirements/base.txt`가 `Django>=4.0,<4.1` · `wagtail>=2.16,<2.17`로 묶여 있다. 셋업이 쓰는 `setup/lock-2022.txt`는 38개를 모두 `==`로 고정했다.
  - Wagtail 8.1은 django-filter · Willow · beautifulsoup4 · draftjs_exporter의 하한을 올리고 새 의존성 7개(django-ninja · pydantic · django-tasks · modelsearch · laces · swapper · django-permissionedforms)를 더한다.
  - 공식 권고는 "기능 릴리스 하나씩, Django · Python은 Wagtail과 따로"다. 이번 방향("목표 판으로 한 번에")과 다르다.
- **얽힘:** P2(같은 설치에서 범위를 함께 맞춘다) · P11(한 번에 올릴 때의 migrate 순서)
- **완료 상태:** 새 가상환경에 Python 3.12 · Django 6.0.x · Wagtail 8.1.x가 깔렸고, `pip check`가 통과한다. `requirements/base.txt`가 그 판을 가리킨다.
- **확인 방법:**
  - `py -3.12 ..\setup\kituv.py pip list -p .venv` → python 3.12 · django 6.0.x · wagtail 8.1.x
  - `py -3.12 ..\setup\kituv.py pip check -p .venv` → "All installed packages are compatible"
  - `.\.venv\Scripts\python.exe --version` → Python 3.12.x

## P2. Wagtail 8.1이 묶는 패키지 범위가 Django 6과 어긋난다

- **판정:** 막음(범위 충돌) · **기능:** 블로그(태그) · 메뉴(페이지 트리) · 매장(영업시간) · API
- **근거:** G6 · G7 · G8 · G9
  - django-taggit: Wagtail 8.1은 `>=5.0,<7`인데 Django 6.0을 밝힌 판은 7.0.0뿐이다. 6.x가 Django 6에서 도는지는 **추측**이다.
  - django-treebeard: Wagtail 8.1은 `<6.0`이다. Django 6은 5.0.0부터 지원하고, 5.0.2가 "psycopg 없이 Django 6에서 import 오류"를 고쳤다(SQLite만 쓰는 이 앱에 해당).
  - django-modelcluster: `>=6.5,<7.0`. djangorestframework: `>=3.18.0,<4.0`.
  - 쓰는 곳:
    - 블로그 태그: `blog/models.py:7,10,74` `ClusterTaggableManager` · `Tag`
    - 영업시간: `locations/models.py:7` `ParentalKey`
    - 메뉴: `base/templatetags/navigation_tags.py` `get_children().live().in_menu()`
- **얽힘:** P1과 같은 설치에서 함께 맞춘다.
- **완료 상태:**
  - taggit 6.x · treebeard 5.0.2 이상 6.0 미만 · modelcluster 6.5 이상 · DRF 3.18 이상이 깔렸고 `pip check`가 통과한다.
  - 블로그 태그 · 메뉴 · 매장 영업시간 테스트가 통과한다.
- **확인 방법:**
  - `py -3.12 ..\setup\kituv.py pip list -p .venv`에서 네 패키지의 판을 본다.
  - `.\.venv\Scripts\python.exe manage.py test` → 블로그 · 메뉴 · 매장 테스트 통과
  - 서버(`.\.venv\Scripts\python.exe manage.py runserver 8040`)를 띄운다. http://127.0.0.1:8040/blog/tags/yeast/ 에서 글 3개가 보이는지, 위 메뉴로 모든 화면에 가는지 본다.

## P3. 옛 경로 `wagtail.core`를 앱 코드와 마이그레이션이 쓴다

- **판정:** 막음 · **기능:** 전체 · 데이터
- **근거:** G14 · G15
  - 앱 코드 14줄이 이 경로를 쓴다: `base/models.py` · `base/blocks.py` · `blog/models.py` · `breads/models.py` · `locations/models.py` · `search/views.py:5` · `urls.py:9` · `base/templatetags/navigation_tags.py:3` · `base/management/commands/load_initial_data.py:8`
  - `settings/base.py`의 `INSTALLED_APPS`에 `'wagtail.core'`가 있다.
  - 마이그레이션 8파일 36줄도 쓴다: `base` 0001 · 0002, `blog` 0001 · 0003, `breads` 0001 · 0003, `locations` 0001 · 0003
  - Wagtail 3.0에서 경로가 바뀌고 5.0에서 제거됐다. `wagtail updatemodulepaths`는 정규식으로 마이그레이션까지 고친다(소스).
- **얽힘:** P4 · P5 · P7과 같은 파일을 고친다. 마이그레이션을 고치므로 P11과도 얽힌다.
- **완료 상태:**
  - 저장소의 `.py`에 `wagtail.core`가 하나도 없다.
  - `manage.py check`가 오류 없이 끝나고, `makemigrations --check --dry-run`이 "No changes detected"를 낸다.
- **확인 방법:**
  - `git grep -n "wagtail.core" -- "*.py"` → 출력 없음
  - `.\.venv\Scripts\python.exe manage.py check` → "System check identified no issues"
  - `.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run` → "No changes detected"

## P4. 관리 화면용 API가 모델과 hooks 맨 위에서 import된다

- **판정:** 막음 · **기능:** 전체(관리 화면은 범위 밖이지만 import가 실패하면 앱이 뜨지 않는다)
- **근거:** G16 · G17
  - `wagtail.admin.edit_handlers` · `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel`은 `base` · `blog` · `breads` · `locations`의 `models.py` 맨 위에 있다. 3.0에서 `wagtail.admin.panels` · `FieldPanel`로 바뀌고 5.0에서 제거됐다.
  - `wagtail.contrib.modeladmin`은 `base/wagtail_hooks.py:1`과 `INSTALLED_APPS`에 있다. 5.1에서 deprecated, 6.0에서 제거됐고 대안은 `SnippetViewSet` 또는 `wagtail-modeladmin` 패키지다.
- **얽힘:** P3과 같은 `models.py`를 고친다.
- **완료 상태:** 저장소에 위 이름이 없고, 앱이 뜬다. 관리 화면에서 같은 메뉴(빵 원산지 · 종류 · 재료, 사람, 푸터 글)가 보이는지는 범위 밖이라 사람이 정한다.
- **확인 방법:**
  - `git grep -nE "edit_handlers|StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel|contrib.modeladmin" -- "*.py"` → 마이그레이션 밖에 출력 없음
  - `.\.venv\Scripts\python.exe manage.py check` → 오류 없음

## P5. 모든 화면이 쓰는 Font Awesome 패키지가 새 판에서 깨진다

- **판정:** 막음 · **기능:** 전체 · 메뉴
- **근거:** G4 · G26
  - wagtailfontawesome 1.1.4의 `wagtail_hooks.py`는 `wagtail.core`(5.0에서 제거)와 `pkg_resources`(setuptools 82.0.0에서 제거)를 import한다. README가 "should no longer be used!"라고 한다.
  - 모든 화면이 `templates/includes/head.html:30-31`에서 `{% load wagtailfontawesome %}{% fontawesome_css %}`를 부른다.
  - 아이콘을 쓰는 곳은 빵 부스러기의 홈 링크(`templates/tags/breadcrumbs.html:11`, 아이콘만 보이고 글자 "Home"은 `hidden`)와 푸터 아이콘(`templates/includes/footer.html:9-27`)이다.
- **얽힘:** P3(같은 `wagtail.core` 원인). 아이콘을 무엇으로 대신할지는 사람이 정한다(예: 같은 Font Awesome 4 CSS를 저장소 static에 두기 — **추측**).
- **완료 상태:**
  - `INSTALLED_APPS`와 requirements에 wagtailfontawesome이 없다.
  - 모든 화면이 200으로 뜨고, 빵 부스러기의 홈 링크와 푸터 아이콘이 원본처럼 보인다.
- **확인 방법:**
  - `git grep -n wagtailfontawesome` → 출력 없음
  - 서버를 띄우고 http://127.0.0.1:8040/breads/bagel/ 을 연다. 위쪽 빵 부스러기 맨 앞의 집 아이콘과 아래 푸터의 동그란 아이콘 세 개가 보이는지, 집 아이콘을 누르면 홈으로 가는지 본다.

## P6. debug-toolbar가 Django 6을 지원하지 않는 판으로 묶여 있다

- **판정:** 막음 · **기능:** 전체
- **근거:** G5
  - `requirements/base.txt`가 `django-debug-toolbar>=3.2,<4`다. 3.8.1은 Django 3.2–4.1 · Python 3.7–3.11만 밝힌다. Django 6.0은 6.2.0부터, 최신 9.0.0은 `django>=5.2`다.
  - 무조건 쓰는 곳: `urls.py:5,24` · `settings/base.py:66`(앱) · `:78`(미들웨어)
- **얽힘:** P1(같은 설치에서 판을 정한다)
- **완료 상태:** Django 6을 지원하는 판이 깔렸거나 개발 설정에서만 쓰도록 빠졌고, 앱이 뜬다. 어느 쪽으로 할지는 사람이 정한다.
- **확인 방법:**
  - `py -3.12 ..\setup\kituv.py pip list -p .venv`에서 django-debug-toolbar의 판(6.2.0 이상)을 보거나 목록에 없음을 본다.
  - `.\.venv\Scripts\python.exe manage.py check` → 오류 없음

## P7. StreamField 본문을 JSONField로 바꿔야 한다

- **판정:** 막음(Wagtail 5.0 단계) · 위험(데이터) · **기능:** 블로그 · 빵 · 매장 본문, 데이터
- **근거:** G18 · G34
  - `use_json_field`가 없는 StreamField가 7개다: `base/models.py:124,174,306,350` · `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142`
  - 5.0은 "StreamField definitions must include `use_json_field=True`"이고, 6.0부터는 늘 JSONField다.
  - DB의 `body` 열은 지금 `text` 형이다. TextField → JSONField 마이그레이션이 필요하다.
  - 바뀐 뒤 값이 같은지는 문서에 없다(**추측**).
- **얽힘:** P3(같은 `models.py`) · P11(마이그레이션 순서)
- **완료 상태:**
  - `makemigrations --check --dry-run`이 "No changes detected"를 낸다.
  - 복사본 DB에 migrate한 뒤 블로그 · 빵 · 매장 상세의 본문이 원본과 같고, 페이지 31 · 이미지 37이 그대로다.
- **확인 방법:**
  - `.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run` → "No changes detected"
  - `.\.venv\Scripts\python.exe manage.py test` → 데이터 · 블로그 · 빵 · 매장 테스트 통과
  - 서버를 띄우고 http://127.0.0.1:8040/blog/wild-yeast/ 의 본문을 원본 서버의 같은 화면과 나란히 본다.

## P8. 검색 기록(`Query`)이 다른 앱으로 옮겨졌다

- **판정:** 막음 · **기능:** 전체(`urls.py`가 `search/views.py`를 import한다) · 검색
- **근거:** G19 · G33
  - `search/views.py:6` `from wagtail.search.models import Query`와 `Query.get()` · `add_hit()`. 5.0에서 `wagtail.contrib.search_promotions.models.Query`로 옮겨졌고 6.0에서 옛 경로가 없어졌다.
  - `INSTALLED_APPS`에는 `wagtail.contrib.search_promotions`가 이미 있다.
- **얽힘:** P9(같은 검색 화면) · P11. 옛 검색 기록 3행의 복사는 이 문제와 함께 정해야 한다(「올리지 않은 줄」 G33 참고).
- **완료 상태:** `/search/?q=bread`가 200이고, 검색하면 새 표의 그 검색어 hit가 1 늘어난다.
- **확인 방법:**
  - `git grep -n "wagtail.search.models" -- "*.py"` → 마이그레이션 밖에 출력 없음
  - `.\.venv\Scripts\python.exe manage.py test` → 검색 테스트 통과

## P9. 검색이 새 라이브러리로 바뀌어 결과가 달라질 수 있다

- **판정:** 위험 · **기능:** 검색
- **근거:** G20
  - 7.2부터 외부 라이브러리 modelsearch가 검색을 처리한다. 설정 키 `INDEX`(`settings/base.py:182`)는 7.2에서 `INDEX_PREFIX`로 바뀌고 8.0에서 옛 이름이 제거됐다.
  - 7.4에서 SQLite 순위 매기기가 추가됐다. 5.0에서 "SQLite FTS에서 상관없는 모델이 섞이는 것을 막음" 버그 수정이 있었다.
  - 색인(`wagtailsearch_indexentry` 72행)을 다시 만들어야 하는지는 문서에 없다(**추측**).
  - 뷰는 Blog · Bread · Location을 따로 검색한 뒤 `Page.objects.filter(id__in=…)`로 합친다(`search/views.py:23-36`). 그래서 순위보다 **맞는 결과의 집합**이 바뀌는지가 위험이다.
- **얽힘:** P8(같은 화면)
- **완료 상태:** 검색어별 결과가 원본과 같다. 원본 결과(1단계 확인):
  - `bread` → 6건: bagel · black-bread · bread-circuses · icelandic-baking · joy-baking-soda · sliced-bread
  - `chocolate` → 7건: 매장 6곳과 desserts-benefits
  - `yeast` → 1건: wild-yeast
  - `zzzz` → "No results found"
- **확인 방법:**
  - `.\.venv\Scripts\python.exe manage.py test` → 검색 테스트 통과
  - 서버를 띄우고 http://127.0.0.1:8040/search/?q=bread 와 `?q=chocolate`의 결과 수와 링크를 위 목록과 맞춰 본다.

## P10. 외부 연동 API의 내부가 바뀐다

- **판정:** 위험 · **기능:** 외부 연동 API
- **근거:** G23 · G9
  - 8.1 노트는 v2 API가 "바뀐 것 없이 지원"된다고 한다. 2.16.3과 8.1 소스를 비교하면 기본 필드 · meta 필드 · `order_by("id")` · 한 번에 20개가 같다(소스).
  - 바뀐 것: 사이트 결정이 `SiteFilterValidator`로 바뀌었고, `?site=` · `?html_path=` · `?rich_text_format=`가 추가됐고, DRF가 3.15에서 3.18로 오른다.
  - 값(날짜 형식 · `detail_url` · `html_url`)이 그대로인지는 **추측**이다.
  - 8.2에서 deprecated 경고, 9.0에서 제거 예정이다(8.1 목표에는 영향 없음).
- **얽힘:** P1 · P2(DRF 판)
- **완료 상태:** `/api/v2/pages/` 응답의 항목 이름과 값이 원본 응답과 같다(`total_count` 30, 항목 키 `id` · `meta` · `title`, meta 값 포함).
- **확인 방법:**
  - `.\.venv\Scripts\python.exe manage.py test` → API 테스트 통과(원본 응답과 비교하는 테스트)
  - 서버를 띄우고 http://127.0.0.1:8040/api/v2/pages/ 와 원본 서버의 같은 주소를 나란히 열어 `meta.total_count`와 첫 항목을 맞춰 본다.

## P11. 목표 판으로 한 번에 migrate하면 마이그레이션 순서 문제가 생길 수 있다

- **판정:** 위험 · **기능:** 데이터
- **근거:** G3 · G33 · G35
  - Wagtail 공식 문서는 "`makemigrations`는 한 번에 스키마 변경이 너무 많으면 실패하기 쉽다"고 한다.
  - 5.x에서만 도는 데이터 복사가 있다: 검색 기록, `wagtailsearchpromotions` 0004. 6.0에서는 이 복사가 빈 마이그레이션이 되고, `wagtailsearch` 0008이 옛 표를 지운다(소스).
  - core 마이그레이션을 squash하거나 지운 기록은 찾지 못했다(**추측**: 옛 마이그레이션이 남아 있어 순서대로 적용된다).
- **얽힘:** P1 · P3 · P7 · P8. 공통 규칙의 "한 번에 올린다"와 공식 권고 "하나씩"이 부딪히는 자리다. 막히면 기준점으로 돌아와 판을 나눠 올린다(`issue` 슬라이드 3번).
- **완료 상태:** 원본 DB **복사본**에 목표 판으로 `migrate`가 오류 없이 끝나고, 페이지 31 · 이미지 37이 그대로다.
- **확인 방법:**
  - 복사본 DB로 `.\.venv\Scripts\python.exe manage.py migrate`를 실행한다(원본 `bakerydemodb`에는 하지 않는다).
  - `.\.venv\Scripts\python.exe manage.py showmigrations`에 `[ ]`가 없는지 본다.
  - `.\.venv\Scripts\python.exe manage.py test` → 데이터 테스트 통과

## P12. Pillow 9.5는 Python 3.12에서 지원 밖이다

- **판정:** 위험 · **기능:** 데이터(이미지) · 모든 화면의 그림
- **근거:** G11
  - Wagtail 8.1의 요구 `Pillow>=9.1.0` 안이라 설치 범위 문제는 아니다.
  - 9.5.0에는 cp312 Windows 휠이 있다(issue 슬라이드의 "설치 파일이 없다"와 다름). 하지만 Pillow 공식 지원 표는 Python 3.12를 10.1부터 지원한다.
  - 알려진 취약점의 절반이 Pillow라는 것이 issue 슬라이드의 문제 제기다.
- **얽힘:** P1(같은 설치)
- **완료 상태:** Pillow 10.1 이상(공식 지원 판)이 깔렸고, 모든 화면의 그림과 새 렌디션이 뜬다.
- **확인 방법:**
  - `py -3.12 ..\setup\kituv.py pip list -p .venv`에서 pillow 판을 본다.
  - 서버를 띄우고 http://127.0.0.1:8040/breads/ 와 http://127.0.0.1:8040/gallery/ 의 그림이 모두 보이는지 본다.

## P13. 블로그 태그 화면의 순서가 기본 정렬에 기댄다

- **판정:** 위험(낮음) · **기능:** 블로그
- **근거:** G21
  - `BlogIndexPage.get_posts()`(`blog/models.py:206-210`)에 `order_by`가 없어, 태그 화면 순서가 기본 정렬(treebeard 경로)에 기댄다.
  - 글 목록(`blog/models.py:170-175`)은 `-date_published`이고, 날짜가 모두 달라 순서가 안정적이다.
  - 기본 정렬이 판을 올린 뒤에도 같은지는 **추측**이다.
- **얽힘:** 없음
- **완료 상태:** `/blog/`와 `/blog/tags/yeast/`의 글 순서가 원본과 같다.
- **확인 방법:**
  - `.\.venv\Scripts\python.exe manage.py test` → 블로그 테스트 통과
  - 서버를 띄우고 http://127.0.0.1:8040/blog/tags/yeast/ 의 글 3개 순서를 원본 서버와 맞춰 본다.

## P14. 문의 제출 데이터와 메일 보내기 경로가 바뀐다

- **판정:** 위험(낮음) · **기능:** 문의
- **근거:** G22
  - 3.0에서 `FormSubmission.form_data`가 TextField → JSONField로 바뀐다(원본에 제출 1건이 있다).
  - 3.0 뒤로 폼 필드 `name` 생성 규칙이 바뀐 기록은 없다(**추측**: subject · your_name · your_email · purpose · body 그대로).
  - Django 6.0이 `send_mail` 위치 인자를 deprecated했다(2028에 오류). Wagtail 내부 호출이라 영향은 **추측**이다.
- **얽힘:** P11(마이그레이션)
- **완료 상태:** `/contact-us/`에 같은 필드가 보이고, 보내면 감사 화면("Thanks! We've received your message…")이 뜨며 제출이 1건 저장된다.
- **확인 방법:**
  - `.\.venv\Scripts\python.exe manage.py test` → 문의 테스트 통과
  - 서버를 띄우고(복사본 DB) http://127.0.0.1:8040/contact-us/ 에서 문의를 하나 보내 감사 화면을 본다.

---

## 올리지 않은 줄

| gap.md | 항목 | 올리지 않은 이유 |
|---|---|---|
| G12 | django-dotenv | 소스가 표준 라이브러리(`os` · `re` · `sys` · `warnings`)만 써서 3.12에서 돌 것으로 보인다(**추측**). P1 설치 뒤 `manage.py check`로 함께 확인된다 |
| G13 | `requirements/production.txt` | 배포용이라 체크리스트 밖이다. 배포할 때 따로 올린다 |
| G24 | 매장 `is_open()`의 화 · 목 | 판과 상관없는 지금 동작이다(올려도 같다). 테스트에서 시각을 고정할 때만 주의한다 |
| G25 | `USE_L10N` · `BASE_URL` · `DEFAULT_AUTO_FIELD` | 막지 않고 체크리스트 기능에도 영향이 없다(`USE_L10N`은 이미 True와 같은 동작, `BASE_URL`은 관리 알림 메일용, `DEFAULT_AUTO_FIELD`는 명시돼 있다) |
| G27 | StreamField 블록 CSS 클래스 추가 | HTML 클래스가 하나 더 붙을 뿐 기능은 같다 |
| G28 | `{% wagtailuserbar %}` | 로그인한 편집자에게만 보인다. 유저 화면 기능이 아니다 |
| G29 | 렌디션 JPEG 품질 | 새로 만드는 그림의 화질만 다르다. 체크리스트 기능이 아니다 |
| G30 | Django 폼 HTML의 `aria-*` 속성 | 폼 동작과 감사 화면은 같다. 체크리스트 기능이 아니다 |
| G31 | jQuery · bootstrap.js(☰ 메뉴) | 저장소 static에 담겨 있어 패키지 올리기가 건드리지 않는다. 지원 끝난 JS는 판 올리기와 따로 풀 문제다 |
| G32 | IE8 스크립트 · 지도 API 키 | 올리기와 무관하다. 지도 키가 public 레포에 올라가 있는 것은 보안 메모로 따로 다룬다 |
| G33 | 검색 기록 표 3행 | 체크리스트(데이터 = 페이지 · 이미지) 밖이다. 다만 **한 번에 migrate하면 복사 없이 지워진다**. 지킬지는 사람이 정한다. 지키면 P8 · P11과 함께 푼다 |
