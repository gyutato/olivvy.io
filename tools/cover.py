"""번역글 서재 목록에 쓰는 디더링 표지 SVG를 만든다.

사용법: python3 tools/cover.py > cover.svg
출력한 <svg>를 public/index.html의 표지 자리(<span class="cover">)에 그대로 넣는다.

표지는 30x40칸이다. CSS에서 한 칸을 정수 픽셀(PC 3px, 모바일 2px)로 그려야
점이 고르게 찍히므로 칸 수를 바꾸면 index.html의 .cover .dither 크기도 같이 바꾼다.
"""

# 4x4 Bayer 행렬: 16단계 농도. 전자잉크 패널의 4비트(16단계) 회색과 수가 같다.
BAYER4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def cover(w: int = 30, h: int = 40) -> str:
    """위가 진하고 아래로 갈수록 옅어지는 ordered dither. 가로로 이어진 점은 rect 하나로 합친다."""
    d = []
    for y in range(h):
        x = 0
        while x < w:
            # 위쪽 진하게, 오른쪽으로 갈수록 살짝 옅게
            tone = 1 - (y / (h - 1)) * 0.95 - (x / (w - 1)) * 0.15
            ink = lambda xx: tone * 16 > BAYER4[y % 4][xx % 4] + 0.5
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
    print(cover())
