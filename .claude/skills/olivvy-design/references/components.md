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
8. 번역글 읽기 화면 (artifact)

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
- 지금 생성기는 모든 글에 같은 표지를 만든다. 두 번째 글이 생기면 글마다 다른 그라데이션(방향, 곡선)을 주는 옵션이 필요하다. 그때 사용자와 정한다.
- `.kicker`는 Silkscreen이라 **한글을 넣지 않는다**(글리프가 없어 다른 폰트로 섞여 보인다). 저자, 날짜 같은 영문과 숫자만.
- hover/focus: 줄 전체를 즉시 반전(`background:var(--ink);color:var(--paper)`). 표지는 `currentColor`로 그려서 같이 뒤집히고, 번호 탭은 반대로 뒤집힌다. `.kicker`, `.desc`의 `--mid`는 반전 상태에서 `inherit`로 바꾼다(검정 바탕 위 회색은 안 읽힌다).

## 5. 링크 줄

```html
<ul class="links"><li><a href="https://github.com/gyutato"><span class="k">GitHub</span><span class="v">github.com/gyutato ↗</span></a></li></ul>
```

- 위아래 2px 선, 높이 44px 이상(누르기 쉬운 크기). 왼쪽은 Silkscreen 라벨, 오른쪽은 Noto 700 값.
- hover/focus 반전은 서재 줄과 같다.
- 공개 링크는 사용자가 준 것만 넣는다. 이메일은 넣지 않기로 했다.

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
- 새 페이지를 만들면 이 스크립트도 넣는다. 번역글 페이지(artifact)에는 아직 없다.

## 8. 번역글 읽기 화면 (artifact)

`public/blog/translations/<slug>/index.html`은 claude.ai artifact의 사본이다. 고칠 때는 사본이 아니라 artifact를 `edit_version`으로 고치고 `read_file`(paths)로 다시 받아 사본을 교체한다. 사본만 고치면 다음 동기화 때 사라진다.

- 스크롤 대신 쪽 넘김(화면 왼쪽/오른쪽 30% 누르기, 화살표 키). 위 막대에 1편/2편 탭, 목차, 글자 크기 버튼(`[14, 16, 18, 20]`, 기본은 화면 폭에 따라 14 또는 16).
- 아래 막대: 이전/다음 버튼, `n / N`, 진행 막대(읽은 부분은 검정, 남은 부분은 점 디더링).
- 홈페이지와 같은 토큰과 `--fs` 기준을 쓴다. 기준을 바꾸면 두 곳 모두 바꾼다.
- 홈과 아직 다른 점(2026-12-12 기준): refresh flash 스크립트와 `::selection` 반전이 없다. 맞출지는 사용자와 정한다.
