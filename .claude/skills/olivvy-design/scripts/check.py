"""olivvy.io 디자인 규칙 중 기계적으로 판정할 수 있는 것만 검사한다.

사용법: python3 .claude/skills/olivvy-design/scripts/check.py [HTML 파일 ...]
인자가 없으면 public/ 아래의 모든 .html을 검사한다. 위반이 하나라도 있으면 종료 코드 1.

규칙 ID는 SKILL.md의 원칙 번호와 짝을 이룬다. 여기서 잡을 수 없는 것(취향, 위계, 배치)은
SKILL.md의 마감 점검표로 사람이 본다.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]

ALLOWED_FONTS = {
    "noto sans kr", "silkscreen", "nanum gothic coding",
    # 글꼴을 못 불러왔을 때의 시스템 fallback
    "apple sd gothic neo", "malgun gothic", "system-ui", "sans-serif",
    "ui-monospace", "menlo", "monospace",
}


def styles(html: str) -> str:
    return "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", html, re.S | re.I))


def text_only(html: str) -> str:
    """태그, style, script를 걷어낸 화면 글자."""
    html = re.sub(r"<(style|script)[^>]*>.*?</\1>", "", html, flags=re.S | re.I)
    return re.sub(r"<[^>]+>", "", html)


def gray_ok(hex6: str) -> bool:
    r, g, b = hex6[0:2], hex6[2:4], hex6[4:6]
    return r == g == b and int(r, 16) % 0x11 == 0


def check(path: pathlib.Path) -> list[str]:
    html = path.read_text(encoding="utf-8")
    css = styles(html)
    bad = []

    def hit(rule, msg):
        bad.append(f"{rule} {msg}")

    # P1 움직임 없음: 전역 reset의 none 외에는 전환, 애니메이션, keyframes를 쓰지 않는다
    for prop in ("transition", "animation"):
        for m in re.finditer(rf"(?<![-\w]){prop}(?:-[a-z-]+)?\s*:\s*([^;}}]+)", css):
            if not m.group(1).strip().startswith("none"):
                hit("P1", f"{prop}: {m.group(1).strip()}")
    if "@keyframes" in css:
        hit("P1", "@keyframes")

    # P3 16단계 회색만: 16진수 색은 r=g=b이고 0x11의 배수. rgb()/hsl()로 색을 만들지 않는다
    for m in re.finditer(r"#([0-9a-fA-F]{3,8})\b", css):
        h = m.group(1).lower()
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        if len(h) != 6 or not gray_ok(h):
            hit("P3", f"#{m.group(1)}")
    for m in re.finditer(r"\b(rgba?|hsla?|oklch|oklab|lab|lch)\(", css):
        hit("P3", f"{m.group(1)}()")
    # 반투명도 회색을 하나 더 만드는 셈이다. 보이거나(1) 안 보이거나(0)만
    for m in re.finditer(r"(?<![-\w])opacity\s*:\s*([^;}]+)", css):
        if m.group(1).strip() not in ("0", "1"):
            hit("P3", f"opacity: {m.group(1).strip()}")

    # P4 픽셀 폰트와 본문 폰트는 정해진 셋뿐
    for m in re.finditer(r"font(?:-family)?\s*:\s*([^;}]+)", css):
        decl = m.group(1)
        for fam in re.findall(r'"([^"]+)"', decl):
            if fam.lower() not in ALLOWED_FONTS:
                hit("P4", f'font "{fam}"')
    for m in re.finditer(r"family=([A-Za-z+]+)", html):
        fam = m.group(1).replace("+", " ").lower()
        if fam not in ALLOWED_FONTS:
            hit("P4", f"웹폰트 {m.group(1)}")

    # P5 각지고 평평하게: 둥근 모서리와 그림자 없음
    for m in re.finditer(r"border(?:-[a-z]+)*-radius\s*:\s*([^;}]+)", css):
        if m.group(1).strip() not in ("0", "0px"):
            hit("P5", f"border-radius: {m.group(1).strip()}")
    for prop in ("box-shadow", "text-shadow"):
        for m in re.finditer(rf"{prop}\s*:\s*([^;}}]+)", css):
            if not m.group(1).strip().startswith("none"):
                hit("P5", f"{prop}: {m.group(1).strip()}")
    for m in re.finditer(r"(?<![-\w])filter\s*:\s*([^;}]+)", css):
        if m.group(1).strip() != "invert(1)":  # refresh flash의 반전 단계만 허용
            hit("P5", f"filter: {m.group(1).strip()}")

    # P7 Noto Sans KR에는 이탤릭이 없어 브라우저가 억지로 기울인다
    if re.search(r"font-style\s*:\s*(italic|oblique)", css):
        hit("P7", "font-style italic/oblique")
    if re.search(r"<(i|em)[\s>]", html, re.I) and not re.search(r"(?<![-\w])(i|em)\s*\{[^}]*font-style\s*:\s*normal", css):
        hit("P7", "<i>/<em>를 기울임 해제 없이 사용")

    # P10 장식용 그림은 보조기술에서 숨기거나 이름을 준다
    for m in re.finditer(r"<(svg|canvas)\b([^>]*)>", html, re.I):
        attrs = m.group(2)
        if "aria-hidden" not in attrs and "aria-label" not in attrs:
            hit("P10", f"<{m.group(1)}>에 aria-hidden도 aria-label도 없음")
    for m in re.finditer(r"<img\b(?![^>]*\balt=)[^>]*>", html, re.I):
        hit("P10", "<img>에 alt 없음")
    # 확대를 막으면 저시력 사용자가 글을 키울 수 없다
    for m in re.finditer(r'<meta\s+name="viewport"\s+content="([^"]*)"', html, re.I):
        if re.search(r"user-scalable\s*=\s*(no|0)|maximum-scale", m.group(1), re.I):
            hit("P10", f"viewport가 확대를 막음: {m.group(1)}")

    # W1 사용자 규칙: 글에 em-dash를 쓰지 않는다
    if "\u2014" in text_only(html):
        hit("W1", "em-dash(U+2014)")

    return bad


def main(args: list[str]) -> int:
    files = [pathlib.Path(a) for a in args] or sorted((ROOT / "public").rglob("*.html"))
    failed = 0
    for f in files:
        bad = check(f)
        rel = f.resolve().relative_to(ROOT) if f.resolve().is_relative_to(ROOT) else f
        if bad:
            failed += 1
            print(f"FAIL {rel}")
            for b in bad:
                print(f"  {b}")
        else:
            print(f"ok   {rel}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
