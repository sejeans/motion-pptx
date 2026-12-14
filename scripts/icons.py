"""아이콘 라이브러리 도구.

사용:
  python icons.py finalize            icons_raw/*.png(1024) → assets/icons/*.png(512, 여백 정리)
  python icons.py sheet [이름 ...]     assets/icons 전체(또는 지정한 것)를 한 장에 모아 _check/icons_sheet.png로 저장
  python icons.py list                라이브러리 아이콘 이름 목록 출력
  python icons.py find 이름 [이름 ...]  덱에 필요한 아이콘 중 라이브러리에 없는 것만 출력 (새로 만들 목록)
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SKILL = Path(__file__).resolve().parents[1]
RAW = SKILL / "assets" / "icons_raw"
LIB = SKILL / "assets" / "icons"
CHECK = SKILL / "_check"
SIZE = 512
FILL = 0.875  # 아이콘이 캔버스에서 차지하는 최대 비율 (기존 젤리 아이콘 37개 실측값)


def finalize(names=None):
    LIB.mkdir(parents=True, exist_ok=True)
    srcs = sorted(RAW.glob("*.png")) if not names else [RAW / f"{n}.png" for n in names]
    for src in srcs:
        im = Image.open(src).convert("RGBA")
        bbox = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
        if bbox:
            im = im.crop(bbox)
        scale = SIZE * FILL / max(im.size)
        im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.LANCZOS)
        out = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
        out.paste(im, ((SIZE - im.width) // 2, (SIZE - im.height) // 2), im)
        out.save(LIB / src.name, optimize=True)
    print(f"finalized {len(srcs)} -> {LIB}")


def sheet(names=None):
    CHECK.mkdir(exist_ok=True)
    files = sorted(LIB.glob("*.png")) if not names else [LIB / f"{n}.png" for n in names]
    cols, c, lab = 10, 150, 22
    rows = (len(files) + cols - 1) // cols
    img = Image.new("RGB", (cols * c, rows * (c + lab)), (238, 241, 255))
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 13)
    except OSError:
        font = ImageFont.load_default()
    for i, f in enumerate(files):
        x, y = (i % cols) * c, (i // cols) * (c + lab)
        im = Image.open(f).convert("RGBA")
        im.thumbnail((c - 20, c - 20))
        img.paste(im, (x + (c - im.width) // 2, y + 8), im)
        d.text((x + c // 2, y + c + 4), f.stem, fill=(26, 33, 64), font=font, anchor="mt")
    out = CHECK / "icons_sheet.png"
    img.save(out)
    print(out)


def names():
    return sorted(p.stem for p in LIB.glob("*.png"))


if __name__ == "__main__":
    cmd, args = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("list", [])
    if cmd == "finalize":
        finalize(args or None)
    elif cmd == "sheet":
        sheet(args or None)
    elif cmd == "list":
        print(" ".join(names()))
    elif cmd == "find":
        have = set(names())
        print(" ".join(n for n in args if n not in have) or "(모두 있음)")
    else:
        print(__doc__)
