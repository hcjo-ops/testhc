# 유지할 기능 — 체크리스트

판 올리기(Wagtail 2.16 → 8.1, Django 4.0 → 6, Python 3.10 → 3.12) 전후로 **그대로여야 하는** 기능이다.

## 유지할 기능

- 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다
- 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다
- 빵: 빵마다 원산지와 종류가 보인다
- 매장: 영업시간과 영업 상태 문구가 보인다
- 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다
- 문의: 문의를 보내면 감사 화면이 뜬다
- 외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다
- 데이터: DB의 페이지와 이미지가 그대로다

## 원칙

- 범위는 유저 화면(`/`)과 외부 연동 API(`/api/v2/pages/`)다. 관리 화면(`/admin/`, `/django-admin/`)은 범위 밖이다.
- 기대값은 지금 사이트(`.venv`, Python 3.10.22 · Django 4.0.10 · Wagtail 2.16.3)가 실제로 내는 결과다.
- 판을 올리면서 테스트와 기대값은 고치지 않는다. 테스트가 깨지면 코드를 고친다.
- 검색과 문의 제출은 DB에 쓴다. 테스트는 원본 `bakerydemodb`가 아니라 테스트 DB나 복사본에서 돌린다.

## 체크리스트

### A. 유저 화면

#### 1. 메뉴
- [ ] 로고 "The Wagtail Bakery"를 누르면 홈 `/`으로 간다
- [ ] 위 메뉴에 Breads, Locations, Blog, Gallery, Contact Us, About이 있고, 각각 `/breads/`, `/locations/`, `/blog/`, `/gallery/`, `/contact-us/`, `/about/`로 간다
- [ ] 목록 화면에서 상세 화면으로 간다(빵 11개, 매장 6곳, 블로그 글 6개). 모든 화면이 200으로 열린다
- [ ] 좁은 화면에서는 ☰ 단추가 보이고, 누르면 메뉴가 열리고 다시 누르면 닫힌다
  - 판을 올릴 때 주의: 지금은 jQuery 1.12.4와 bootstrap.js 3.3.7(`data-toggle="collapse"`)로 동작한다. 프론트 JS를 바꾸면 가장 먼저 깨질 곳이다.

#### 2. 블로그
- [ ] `/blog/`의 글 목록이 지금과 같은 6개, 같은 순서로 나온다
- [ ] 글 상세에 태그 링크가 보인다(예: wild-yeast → fermentation, yeast)
- [ ] 태그를 누르면 그 태그의 글만 남는다(예: `/blog/tags/yeast/` → 3개, "Viewing all blog posts by yeast")

#### 3. 빵
- [ ] `/breads/` 목록에 빵 11개가 나오고, 빵마다 원산지(Origin)와 종류(Type)가 보인다
- [ ] 빵 상세(예: `/breads/bagel/`)에 원산지와 종류가 보인다

#### 4. 매장
- [ ] `/locations/`에 매장 6곳이 나온다(new-york, reykjavik, london, wellington, hofn, akranes)
- [ ] 매장 상세에 요일별 영업시간(Opening hours)이 보이고, 쉬는 요일은 "Closed"로 나온다
- [ ] 매장 상세에 현재 영업 상태 문구가 보인다
  - 이 문구는 현재 시각으로 계산되므로(`LocationPage.is_open()`), 확인할 때 시각을 고정한다.

#### 5. 검색 (`/search/?q=…`)
- [ ] `bread` → 6건: 빵 bagel, black-bread와 블로그 bread-circuses, icelandic-baking, joy-baking-soda, sliced-bread
- [ ] `chocolate` → 7건: 매장 6곳과 블로그 desserts-benefits
- [ ] `yeast` → 1건: 블로그 wild-yeast
- [ ] 결과마다 종류(Blog post / Location / Bread)와 링크가 보인다
- [ ] 맞는 것이 없으면 "No results found", 검색어가 없으면 "You didn’t search for anything!"이 나온다

#### 6. 문의 (`/contact-us/`)
- [ ] 폼에 subject, your_name, your_email, purpose(Comment/Question/Feedback), body 필드가 있다
- [ ] 정상적으로 보내면 감사 화면이 뜬다: "Thanks! We've received your message and will get back to you shortly."
- [ ] 보낸 문의가 1건 저장된다

### B. 외부 연동 API

#### 7. `/api/v2/pages/`
- [ ] 200 JSON이고 최상위 키는 `meta`, `items`, `meta.total_count`는 30이다
- [ ] 항목마다 키는 `id`, `meta`, `title`이다
- [ ] 항목 `meta`의 키는 `type`, `detail_url`, `html_url`, `slug`, `first_published_at`이다
- [ ] 각 항목의 값(id, title, type, slug, html_url 등)이 지금 응답과 같다
- [ ] 필터가 그대로 동작한다: `?type=breads.BreadPage` → 11개
- [ ] 상세 `/api/v2/pages/<id>/`의 항목 이름과 값이 그대로다. `meta`에 위 키 외에 `show_in_menus`, `seo_title`, `search_description`, `alias_of`, `parent`, `locale`가 더 있다

### C. 전제: 데이터

#### 8. DB의 페이지와 이미지
- [ ] 페이지 31개(모두 live)이고, 페이지 트리(경로와 종류)가 그대로다
- [ ] 이미지 37개가 그대로다

## 아직 확인하지 않은 것

아래 기대값은 지금 사이트에서 아직 실제로 확인하지 않았다. 테스트를 만들 때 원본 DB에서 읽어 기준값으로 고정한다.

- 항목 `meta` 키: 목록 항목의 `meta` 키 다섯 개는 실제 응답에서 확인하지 않았고, 상세 응답에서 미루어 적은 것이다.
- 값으로만 확인할 수 있는 것: 블로그 글 목록의 실제 순서, 빵 11개의 원산지와 종류 값, 매장별 영업시간, API 30개 항목의 전체 값.
- ☰ 메뉴의 열림과 닫힘: 마크업만 확인했다. 실제로 열리고 닫히는지는 브라우저에서 확인한다.
