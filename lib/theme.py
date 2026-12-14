"""색 테마와 배경 이미지.

기본은 파랑보라('blue'). 사용자가 색을 요청하면 프리셋 이름이나
{'BLUE': 'RRGGBB', 'VIOLET': 'RRGGBB'}처럼 바꿀 색만 넘긴다. 배경 이미지는 테마 색으로 다시 그린다.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

BASE = dict(
    INK="1A2140",      # 제목, 본문 진한 글씨
    BODY="4B5574",     # 설명 글씨
    MUTED="8790AD",    # 흐린 글씨 (지난 장, 쪽번호)
    FAINT="C9D0E3",    # 아주 흐린 선, 남은 장
    SHADOW="3A4A85",   # 카드 그림자
    BLUE="4D6BFE",     # 주 강조색
    VIOLET="8E6CF6",   # 보조 강조색 (그라데이션 끝)
    SKY="8FB4FF",      # 연한 선, 화살표
    NAVY="24307A",     # 진한 강조
    TINT="EEF1FF",     # 강조색의 아주 옅은 바탕
    TINTV="F3EEFF",    # 보조색의 아주 옅은 바탕
    ON_DARK_SUB="DCE3FF",  # 섹션 표지(진한 배경) 위 작은 글씨
    GRAY_BAR="CBD2E8",     # 비교 대상 막대
    AMBER="E08A00", AMBER_T="FFF3DA",   # 주의
    GREEN="0FA678", GREEN_T="E2F7EE",   # 통과
    RED="E5484D", RED_T="FDECEE",       # 실패
    # 배경 그림 색
    BG_TOP="F9FAFF", BG_BOTTOM="EEF2FB", BG_BLOBS=("C9D8FF", "E3D9FF", "CDEFFF"),
    SEC_FROM="3550EE", SEC_TO="7A57EE", SEC_BLOBS=("9FB8FF", "B89BFF", "7FD3FF"), GLOW="B7C8FF",
)

PRESETS = {
    "blue": {},
    "green": dict(BLUE="0F9D7A", VIOLET="2BB6A3", SKY="8FD9C4", NAVY="0B5E4B", TINT="E6F7F2", TINTV="EAF8F6",
                  ON_DARK_SUB="D6F5EC", SHADOW="2E6B5C", BG_BLOBS=("C6EEDF", "D3F1EC", "D8F3E3"),
                  SEC_FROM="0E8A6C", SEC_TO="2AA897", SEC_BLOBS=("8FE0C8", "9AE6DA", "B7F0D9"), GLOW="B5EEDB"),
    "orange": dict(BLUE="F06A1D", VIOLET="F5A524", SKY="FFC08A", NAVY="8A3A0E", TINT="FFF1E8", TINTV="FFF6E5",
                   ON_DARK_SUB="FFE7D6", SHADOW="7A4A2E", BG_BLOBS=("FFDCC4", "FFE9C2", "FFE2D2"),
                   SEC_FROM="E4561A", SEC_TO="F39A1F", SEC_BLOBS=("FFB98A", "FFD08A", "FFC9A8"), GLOW="FFD2B0"),
    "red": dict(BLUE="E0313B", VIOLET="F0607A", SKY="F7A1A8", NAVY="7A1820", TINT="FDECEE", TINTV="FDEEF3",
                ON_DARK_SUB="FFDDE1", SHADOW="7A2E36", BG_BLOBS=("FAD0D4", "FBD9E4", "FDE3D8"),
                SEC_FROM="C8222E", SEC_TO="E8506A", SEC_BLOBS=("F79AA2", "F7A8C0", "FBBFA8"), GLOW="F8C2C8"),
    "mono": dict(BLUE="2B2F3A", VIOLET="5A6070", SKY="A8AEBB", NAVY="15181F", TINT="F0F1F4", TINTV="F3F3F5",
                 ON_DARK_SUB="DADDE3", SHADOW="30343D", BG_BLOBS=("E2E4EA", "E8E8EE", "E4E8EC"),
                 SEC_FROM="23262E", SEC_TO="4A505E", SEC_BLOBS=("5A6070", "6A6F7C", "505868"), GLOW="C8CCD5"),
}


def resolve(name_or_dict):
    t = dict(BASE)
    if isinstance(name_or_dict, dict):
        t.update(name_or_dict)
    else:
        t.update(PRESETS[name_or_dict])
    return t


W, H = 1920, 1080


def _h(s):
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def _grad(c1, c2, diag=False):
    """세로(또는 대각) 그라데이션. 작은 그림을 그려 늘려서 빠르게 만든다"""
    w, h = 192, 108
    im = Image.new("RGB", (w, h))
    px = im.load()
    for y in range(h):
        for x in range(w):
            t = ((x / w) * 0.6 + (y / h) * 0.4) if diag else y / h
            px[x, y] = tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))
    return im.resize((W, H), Image.BICUBIC)


def _blobs(im, spec, blur):
    base = im.convert("RGBA")
    for (cx, cy, r, col, a) in spec:
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=int(255 * a))
        m = m.filter(ImageFilter.GaussianBlur(blur))
        solid = Image.new("RGBA", (W, H), col + (255,))
        solid.putalpha(m)
        base.alpha_composite(solid)
    return base.convert("RGB")


def make_backgrounds(t, outdir):
    """bg_light(본문), bg_section(섹션 표지), glow(아이콘 뒤 빛 번짐). 같은 색이면 다시 그리지 않는다."""
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    key = "-".join([t["BG_TOP"], t["BG_BOTTOM"], *t["BG_BLOBS"], t["SEC_FROM"], t["SEC_TO"], *t["SEC_BLOBS"],
                    t["GLOW"]])
    stamp = outdir / ".theme"
    paths = {k: outdir / f"{k}.png" for k in ("bg_light", "bg_section", "glow")}
    if stamp.exists() and stamp.read_text() == key and all(p.exists() for p in paths.values()):
        return paths
    b = [_h(c) for c in t["BG_BLOBS"]]
    bg = _blobs(_grad(_h(t["BG_TOP"]), _h(t["BG_BOTTOM"])),
                [(1720, 60, 430, b[0], .55), (120, 1040, 430, b[1], .5), (1800, 1060, 300, b[2], .45)], 170)
    bg.save(paths["bg_light"])
    s = [_h(c) for c in t["SEC_BLOBS"]]
    sec = _blobs(_grad(_h(t["SEC_FROM"]), _h(t["SEC_TO"]), diag=True),
                 [(1550, 180, 520, s[0], .45), (180, 950, 420, s[1], .35), (1700, 1000, 300, s[2], .3)], 190)
    sec.save(paths["bg_section"])
    m = Image.new("L", (800, 800), 0)
    ImageDraw.Draw(m).ellipse((150, 150, 650, 650), fill=200)
    g = Image.new("RGBA", (800, 800), _h(t["GLOW"]) + (255,))
    g.putalpha(m.filter(ImageFilter.GaussianBlur(110)))
    g.save(paths["glow"])
    stamp.write_text(key)
    return paths
