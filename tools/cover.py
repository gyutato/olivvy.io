"""서재 목록(번역글, 프로젝트)에 쓰는 디더링 표지 SVG를 만든다.

사용법: python3 tools/cover.py [down|diagonal|up] > cover.svg
출력한 <svg>를 public/index.html의 표지 자리(<span class="cover">)에 그대로 넣는다.

글마다 진한 쪽의 방향만 다르게 한다(2026-12-13 결정). 점 크기와 패턴은 모두 같다.
  down      No.01: 위가 진하고 아래로 갈수록 옅어진다
  diagonal  No.02: 왼쪽 위가 진하고 오른쪽 아래로 갈수록 옅어진다
  up        프로젝트 No.01: 아래가 진하고 위로 갈수록 옅어진다

표지는 30x40칸이다. CSS에서 한 칸을 정수 픽셀(PC 3px, 모바일 2px)로 그려야
점이 고르게 찍히므로 칸 수를 바꾸면 index.html의 .cover .dither 크기도 같이 바꾼다.
"""

# 4x4 Bayer 행렬: 16단계 농도. 전자잉크 패널의 4비트(16단계) 회색과 수가 같다.
BAYER4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def cover(direction: str = "down", w: int = 30, h: int = 40) -> str:
    """방향에 따라 옅어지는 ordered dither. 가로로 이어진 점은 rect 하나로 합친다."""
    d = []
    for y in range(h):
        x = 0
        while x < w:
            # down: 위쪽 진하게, 오른쪽으로 갈수록 살짝 옅게. 이어진 점은 시작 칸의 농도를 끝까지 쓴다
            # (칸마다 계산하면 16칸이 달라지는데, 지금 No.01 표지가 이 결과라 그대로 둔다)
            start_tone = 1 - (y / (h - 1)) * 0.95 - (x / (w - 1)) * 0.15

            def tone(xx):
                if direction == "diagonal":
                    # 왼쪽 위 진하게, 오른쪽 아래로 갈수록 옅게. 가로 변화가 커서 칸마다 계산한다
                    return 1 - (xx / (w - 1) + y / (h - 1)) / 2 * 0.95
                if direction == "up":
                    return 1 - (1 - y / (h - 1)) * 0.95
                return start_tone

            ink = lambda xx: tone(xx) * 16 > BAYER4[y % 4][xx % 4] + 0.5
            if ink(x):
                start = x
                while x < w and ink(x):
                    x += 1
                d.append(f"M{start} {y}h{x - start}v1h-{x - start}z")
            else:
                x += 1
    return (
        f'<svg class="dither" viewBox="0 0 {w} {h}" aria-hidden="true" shape-rendering="crispEdges">'
        f'<path d="{"".join(d)}"/></svg>'
    )


if __name__ == "__main__":
    import sys

    print(cover(sys.argv[1] if len(sys.argv) > 1 else "down"))
