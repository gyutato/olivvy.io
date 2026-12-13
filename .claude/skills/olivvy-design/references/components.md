# 컴포넌트 목록

지금 사이트에 있는 부품들이다. 새로 만들기 전에 여기서 고른다. 코드는 `public/index.html`이 원본이고,
여기 적힌 것은 쓰임과 규칙, 핵심 마크업이다. 값을 바꿨다면 이 문서도 같이 고친다.

## 목차

1. 기기 막대 (상태 표시줄, 아래 막대)
2. 대문 (디더링 이름)
3. 섹션 라벨
4. 서재 줄과 디더링 표지
5. 링크 줄
6. 터미널 프롬프트와 배지
7. Refresh flash
8. 번역글 읽기 화면
9. 그림 (번역글 도표)
10. 프로젝트 페이지

---

## 1. 기기 막대

전자잉크 기기의 위아래 테두리. 모든 페이지가 같은 틀을 쓴다(번역글 페이지의 `header.bar`, `footer.bar`와 같은 높이와 선).

```html
<header class="bar"><span>olivvy.io</span><span class="gap"></span><time id="clock"></time></header>
...
<footer class="bar"><span>© 2026 olivvy</span><span class="gap"></span><span>Last refresh 2026.12.12</span></footer>
```

- `min-height:44px`, 위 막대는 아래쪽 2px 선, 아래 막대는 위쪽 2px 선. safe-area inset을 padding에 더한다.
- 글자는 Silkscreen 대문자, `calc(var(--fs) * 11 / 14)`. 아래 막대는 `* 9 / 14`에 `--mid`.
- 시계는 분이 바뀔 때만 다시 그린다(초를 보여주면 기기가 쉬지 않고 깜빡이는 것처럼 보인다). `MM.DD DOW HH:MM`.
- `Last refresh` 날짜는 손으로 고친다. 배포할 때 오늘 날짜로 바꾼다.

## 2. 대문

이름을 표지와 같은 크기의 디더링 점으로 그린 `<canvas>`. 큰 픽셀로 글자를 찍지 않는다(사용자가 "커밋 잔디밭 같다"며 기각했다).

```html
<h1 class="hero"><canvas aria-hidden="true"></canvas><span class="name">olivvy</span></h1>
```

- 스크립트가 그리기 전, 또는 스크립트가 없을 때는 `.name` 글자가 그대로 보인다. 다 그리면 `.drawn`을 붙여 글자를 시각적으로만 숨긴다(스크린리더는 계속 읽는다).
- 알고리즘: Noto Sans KR 900으로 이름을 그려 칸마다 덮인 비율(4x4 초과 표본)을 재고, 그 비율에 세로 그라데이션(위 1.0에서 아래 0.38)을 곱한 뒤 Bayer 4x4로 점을 찍는다. 오른쪽 아래 2칸 거리에 0.2 농도의 점 그림자.
- 점 크기: PC 3px, 520px 이하 2px. 실제 픽셀은 `Math.round(cell * devicePixelRatio)`로 정수로 맞춘다. 정수가 아니면 점 크기가 들쭉날쭉해진다.
- 다시 그리는 때: 폭이 바뀔 때(ResizeObserver), 라이트/다크가 바뀔 때. 같은 조건이면 다시 그리지 않는다.
- 조정할 수 있는 값: 그라데이션 하한(0.38), 그림자 거리와 농도, 점 크기. 사용자가 한때 가로 그라데이션과 4px 점으로 바꿨다가 "이상해졌다"며 되돌렸다. 크게 바꾸기 전에는 먼저 물어본다.

## 3. 섹션 라벨

```html
<h2 class="label" id="t-translations">
  <span>Translations</span><span class="ko">번역</span><span class="rule" aria-hidden="true"></span><span class="n">01</span>
</h2>
```

- 영문은 Silkscreen 대문자, 한글 보조 라벨은 Noto Sans KR 700에 `--mid`, 같은 크기(`1em`).
- `.rule`은 남는 폭을 채우는 점선: `conic-gradient(at 1px 1px,transparent 75%,var(--ink) 0) 0 0/3px 3px`. 번역글 페이지 진행 막대의 남은 부분과 같은 점 디더링이다.
- 개수(`.n`)는 두 자리(`01`)로, `tabular-nums`.

## 4. 서재 줄과 디더링 표지

e-reader 서재처럼 글마다 표지를 붙인 목록. 줄 전체가 링크다.

```html
<ul class="shelf"><li><a href="/blog/translations/<slug>/">
  <span class="cover" aria-hidden="true"><!-- tools/cover.py 출력 --><span class="no">No.01</span></span>
  <span class="meta">
    <span class="kicker">Yi Yang · 2026.03-04</span>
    <span class="title">컨텍스트와 멀티 에이전트</span>
    <span class="desc">한두 문장 설명</span>
  </span>
</a></li></ul>
```

- 표지 SVG는 `python3 tools/cover.py`로 만든다. 30x40칸, PC 90x120px(3px/칸), 모바일 60x80px(2px/칸). 칸 수를 바꾸면 CSS 크기도 정수 배율로 같이 바꾼다.
- 글마다 진한 쪽의 방향만 다르게 한다(2026-12-13 사용자 결정). `python3 tools/cover.py down`은 No.01(위가 진함), `diagonal`은 No.02(왼쪽 위가 진함). `up`은 프로젝트 No.01(아래가 진함). 글이 늘면 방향을 하나 더 만든다. 점 크기와 Bayer 패턴은 바꾸지 않는다.
- 목록은 최신 글이 위에 온다. `.n` 개수도 같이 고친다.
- `.kicker`는 Silkscreen이라 **한글을 넣지 않는다**(글리프가 없어 다른 폰트로 섞여 보인다). 저자, 날짜 같은 영문과 숫자만.
- hover/focus: 줄 전체를 즉시 반전(`background:var(--ink);color:var(--paper)`). 표지는 `currentColor`로 그려서 같이 뒤집히고, 번호 탭은 반대로 뒤집힌다. `.kicker`, `.desc`의 `--mid`는 반전 상태에서 `inherit`로 바꾼다(검정 바탕 위 회색은 안 읽힌다).

## 5. 링크 줄

```html
<ul class="links"><li><a href="https://github.com/gyutato"><span class="k">GitHub</span><span class="v">github.com/gyutato ↗</span></a></li></ul>
```

- 위아래 2px 선, 높이 44px 이상(누르기 쉬운 크기). 왼쪽은 Silkscreen 라벨, 오른쪽은 Noto 700 값.
- hover/focus 반전은 서재 줄과 같다.
- 공개 링크는 사용자가 준 것만 넣는다. 이메일은 넣지 않기로 했다.

### 최근 활동 (링크 줄 바로 아래)

```html
<h3 class="sub" id="t-activity" lang="en">Recent activity</h3>
<ol class="log" aria-labelledby="t-activity">
<li><a href="/projects/qua/"><time datetime="2026-12-13">2026.12.13</time><span class="kind" lang="en">Project</span><span class="what">QUA</span></a></li>
</ol>
```

- 이 사이트에 올라온 것(번역글, 프로젝트)의 기록이다. 날짜와 종류는 Silkscreen(영문과 숫자만), 제목은 Noto 700. 최신이 위. 줄 전체가 그 페이지로 가는 링크이고 hover/focus는 반전.
- 손으로 쓴다. 글이나 프로젝트를 올릴 때 맨 위에 한 줄을 더한다(`Last refresh`와 같이). 줄이 많아지면 오래된 것부터 뺀다.
- 줄 사이는 1px `--faint`, 위아래는 2px. 520px 이하에서는 제목이 날짜와 종류 아래 줄로 내려간다.
- 라벨은 단수 "Recent activity"다(activity는 이 뜻으로는 셀 수 없는 명사로 쓰는 게 보통이다).
- 2026-12-13 경위: 처음엔 프로젝트 페이지에 QUA의 GitHub commit 목록으로 잘못 넣었다가, 사용자가 "메인페이지에 추가하는 걸 말한거야 이 블로그의 최근활동"이라고 해서 홈으로 옮겼다.

## 6. 터미널 프롬프트와 배지

관심사처럼 짧은 키워드 묶음. 문장 안에 나열하면 줄바꿈이 보기 싫게 끊겨서 배지로 바꿨다.

```html
<p class="prompt"><span aria-hidden="true">&gt; </span>currently interested in:<span class="cursor" aria-hidden="true"></span></p>
<ul class="tags"><li>Personal Knowledge Management</li><li>Systems Thinking</li><li>Multi-agent Orchestration</li></ul>
```

- 프롬프트는 Nanum Gothic Coding 700. 커서는 글리프가 아니라 검정 사각형(`.6em x 1.15em`)이고 **깜빡이지 않는다**.
- 배지: 2px 테두리, 모서리 없음, `white-space:nowrap`으로 키워드 중간에서 끊기지 않게, `flex-wrap`과 6px 간격으로 배지 단위로 줄을 바꾼다. 링크가 아니므로 hover 반전 없음.
- 같은 자리에서 기각된 시안: 반전 탭 라벨(반전 강조가 너무 많아짐), 첫 문장 드래그 선택 강조(되돌림), 기울임(가짜 이탤릭).

## 7. Refresh flash

같은 탭에서 다른 페이지로 넘어갈 때 화면 전체가 반전, 검정, 흰색 순으로 70ms씩 깜빡인 뒤 이동한다. 전자잉크가 화면을 통째로 다시 그릴 때의 모습이고, 이 사이트에서 허용하는 유일한 움직임이다.

- 마크업: `<div id="refresh" aria-hidden="true"></div>` 하나. 반전 단계는 `html.negative{filter:invert(1)}`.
- 건너뛰는 경우: `prefers-reduced-motion: reduce`, 수정키(Cmd/Ctrl/Shift/Alt)나 가운데 클릭, `target`이 다른 창, `download`, http(s)가 아닌 링크(mailto 등), 같은 페이지 안의 `#` 이동.
- 뒤로 가기로 돌아왔을 때(bfcache) `pageshow`에서 반전과 덮개를 지운다.
- 이동이 210ms 늦어진다. 키보드 Enter로 링크를 열 때도 `click` 이벤트가 나므로 똑같이 깜빡인다. 한 번 이동에 한 번만 깜빡이므로 초당 3회 깜빡임 기준(WCAG 2.3.1)에는 걸리지 않는다. 단계나 시간을 늘리면 이 기준을 다시 따진다.
- 스크립트가 꺼져 있으면 깜빡임 없이 보통 링크로 동작한다.
- 새 페이지를 만들면 이 스크립트도 넣는다. 첫 번역글(artifact 사본)에만 아직 없다.

## 8. 번역글 읽기 화면

두 종류가 있다.

- `context-and-multi-agent`: claude.ai artifact의 사본. 고칠 때는 사본이 아니라 artifact를 `edit_version`으로 고치고 `read_file`(paths)로 다시 받아 사본을 교체한다. 사본만 고치면 다음 동기화 때 사라진다. 홈과 다른 점: refresh flash 스크립트와 `::selection` 반전이 없다. 맞출지는 사용자와 정한다.
- `unhobbling-agent-harnesses`부터: repo 원본. 첫 글을 틀로 삼고, 홈을 따라 refresh flash와 `::selection` 반전을 넣었다. 직접 고친다.

공통:

- 스크롤 대신 쪽 넘김(화면 왼쪽/오른쪽 30% 누르기, 화살표 키). 위 막대에 목차, 글자 크기 버튼(`[14, 16, 18, 20]`, 기본은 화면 폭에 따라 14 또는 16). 첫 글은 왼쪽에 1편/2편 탭이 있고, 한 편짜리 글은 그 자리에 홈 목록(`/#t-translations`)으로 가는 `olivvy.io` 픽셀 라벨이 있다.
- 아래 막대: 이전/다음 버튼, `n / N`, 진행 막대(읽은 부분은 검정, 남은 부분은 점 디더링).
- 홈페이지와 같은 토큰과 `--fs` 기준을 쓴다. 기준을 바꾸면 모든 페이지를 바꾼다.
- 본문 링크(repo 원본만): 밑줄, hover/focus는 반전. 링크를 누르면 쪽이 넘어가지 않는다. `#` 링크는 브라우저 스크롤 대신 그 요소가 있는 쪽으로 넘긴다. 키보드 focus가 다른 쪽의 링크로 가면 `#view` 스크롤을 0으로 되돌리고 그 쪽으로 넘긴다(그대로 두면 쪽 계산이 어긋난다).

## 9. 그림 (번역글 도표)

원문 도표와 영상은 그대로 넣지 않고 이 기조로 다시 그린 inline SVG로 넣는다(2026-12-13 사용자 결정). 영상은 마지막 장면을 정지 그림으로 옮긴다. 원본 그림이나 영상 링크는 캡션 끝에 남긴다.

```html
<figure>
<div class="panels"><svg viewBox="0 0 390 240" width="390" height="240" style="--w:24.375em" aria-hidden="true">...</svg><svg ...>...</svg></div>
<p class="vh">원문 그림 설명(alt)의 번역</p>
<figcaption><b>그림 2</b>캡션 번역. <a href="...">원본 그림 ↗</a></figcaption>
</figure>
```

- 크기: viewBox 16단위가 1em. 패널 최대 폭 `--w`는 viewBox 폭 / 16(em)이라 그림 속 글자가 본문 크기를 따라간다. 그림 속 글자는 12단위(0.75em) 아래로 내리지 않는다. 패널이 여러 개면 `.panels`가 `flex-wrap`으로 PC에서는 나란히, 모바일에서는 위아래로 놓는다.
- 쪽보다 큰 그림: 스크립트(`fitFigures`)가 `--k`로 패널 폭을 줄여 한 쪽에 넣는다. 글자 크기를 키운 모바일에서 생긴다.
- 표현: 강조(원문의 강조색)는 반전(검정 면 `.fi`, 종이색 글자 `.p`), 기준은 2px 윤곽선(`.ln`), 보조 선과 글자는 `--mid`(`.lm`, `.m`), 숨겨지거나 도달하지 못한 것은 점선(`.dsh`), 옅은 구간은 `--fill`(`.ff`). 선은 `vector-effect:non-scaling-stroke`로 확대해도 2px.
- SVG 안에서는 디더링 점을 쓰지 않는다. viewBox가 늘고 줄면 점 크기가 정수 픽셀에서 벗어나 들쭉날쭉해진다.
- 열이 많은 데이터 그림(예: 6열)은 모바일 폭에서 글자가 너무 작아지므로 같은 숫자를 표로 옮기고, 캡션에 그렇게 했다고 적는다.
- `<svg>`는 `aria-hidden`, 같은 내용은 `.vh` 문단(원문 alt의 번역)으로 남긴다(P10). 숫자는 원문 alt와 대조한다.
- SVG는 HTML 안에 있는 것이 원본이다. 그릴 때 쓴 생성 스크립트는 repo에 두지 않았으니 고칠 때는 SVG를 직접 고친다.

## 10. 프로젝트 페이지

`/projects/<slug>/`. 번역글과 달리 쪽 넘김 없이 홈처럼 스크롤하는 한 장이다. 홈과 같은 기기 막대, 섹션 라벨, 링크 줄, refresh flash를 쓰고, 표와 code, pre, 본문 링크는 번역글과 같은 모양이다. 홈의 Projects 서재 줄(4번)에서 들어온다.

```html
<header class="bar"><a class="home" href="/#t-projects" aria-label="...">olivvy.io</a><span class="gap"></span><time id="clock"></time></header>
<main class="prose">
<p class="kicker" lang="en">Project · Questionably Useful Agents</p>
<h1>QUA</h1>
<p class="lead">한 문단 소개</p>
<ul class="links">...</ul>
<section aria-labelledby="t-layers"><h2 class="label" id="t-layers">...</h2>...</section>
</main>
```

- 위 막대 왼쪽 `olivvy.io`는 홈의 프로젝트 목록으로 가는 링크다(한 편짜리 번역글의 이름표와 같은 자리, 같은 반전).
- 문장은 그 프로젝트의 README에서 가져온다. 지어내지 않는다. README가 바뀌면 손으로 맞춘다.
- 계층 목록(`ol.layers`): README의 ASCII 흐름도를 옮긴 것. `.layer`는 반전된 번호 칸(Silkscreen 숫자), 이름(900), 설명의 세 칸이고 520px 이하에서는 설명이 이름 아래로 내려간다. `.via`는 칸 사이에 무엇이 넘어가는지 적는 `--mid` 줄(위 선은 1px `--faint`). ASCII 그림을 `<pre>`로 그대로 넣으면 모바일 폭을 넘어서 이렇게 옮겼다.
