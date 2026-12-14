"""덱 점검. 사용: python check_deck.py <덱.pptx> [--render] [--no-prose]

잡는 것:
  1. 작은 글씨: 본문 14pt 미만 (흐름표, 쪽번호, 키커처럼 이름에 #chrome이 붙은 상자는 10pt까지 허용)
  2. 화면 금지 문구: 출처, 클릭, 발췌 같은 진행 안내
  3. 문장 끝맺음: 화면 글자가 '~다', '~임', '~함', '~음', '~됨', '~요'로 끝남 (구절로 끝내야 함)
  4. 대본 ▶ 개수와 실제 클릭 수 불일치
  5. 화면 밖으로 나간 도형
  6. 상자보다 길어 보이는 글자 (추정치)
  7. korean-prose check.py (화면 글자, 발표대본.md)
  --render: PowerPoint로 장마다 PNG를 _check/에 내보내고 contact.png를 만든다. 직접 열어 본다.
"""
import re
import subprocess
import sys
from math import ceil
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.util import Emu

HERE = Path(__file__).resolve().parent
MIN_BODY, MIN_CHROME = 14, 10
BANNED = ["출처", "클릭", "발췌", "다음 장", "줄바꿈", "참고:"]
END_BAD = re.compile(r"(다|임|함|음|됨|요|니다|습니다|했음|있음|없음)[.!]?$")
END_OK_WORDS = ("0건", "없음 표시")  # 예외가 필요하면 여기에
PROSE = Path.home() / ".claude" / "skills" / "korean-prose" / "scripts" / "check.py"
NS = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main"}
SW, SH = 13.333, 7.5


def walk(shapes):
    for sh in shapes:
        if sh.shape_type == 6:  # group
            yield from walk(sh.shapes)
        else:
            yield sh


def count_clicks(slide):
    t = slide._element.find(".//p:timing", NS)
    if t is None:
        return 0
    main = t.find(".//p:cTn[@nodeType='mainSeq']", NS)
    if main is None:
        return 0
    n = 0
    for par in main.find("p:childTnLst", NS):
        if par.find(".//p:cond[@evt='onBegin']", NS) is None:
            n += 1
    return n


def est_overflow(sh):
    """글자 폭을 대략 계산해 줄 수를 세고 상자 높이와 비교 (한글 1em, 영문/숫자 0.55em)"""
    tf = sh.text_frame
    if not tf.word_wrap:
        return False
    bw = Emu(sh.width).inches
    bh = Emu(sh.height).inches
    if bw <= 0.2:
        return False
    total = 0.0
    wrapped = False
    for p in tf.paragraphs:
        size = max([r.font.size.pt for r in p.runs if r.font.size] or [18])
        txt = "".join(r.text for r in p.runs)
        if not txt:
            total += size / 72 * 1.15
            continue
        em = sum(1.0 if ord(ch) > 0x2E80 else (0.3 if ch == " " else 0.56) for ch in txt)
        width = em * size / 72
        lines = max(1, ceil(width / bw - 0.02))
        wrapped = wrapped or lines > 1
        sp = p.line_spacing if isinstance(p.line_spacing, float) else 1.15
        total += lines * size / 72 * sp * 1.05
    # 한 줄짜리 큰 글자는 상자 높이보다 글꼴 높이가 커도 실제로는 넘치지 않는다
    return wrapped and total > bh + 0.12


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    path = Path(args[0]).resolve()
    out = path.parent / "_check"
    out.mkdir(exist_ok=True)
    prs = Presentation(path)
    errs, warns, slide_text = [], [], []
    total = 0
    for n, sl in enumerate(prs.slides, 1):
        lines = []
        for sh in walk(sl.shapes):
            x, y = Emu(sh.left or 0).inches, Emu(sh.top or 0).inches
            w, h = Emu(sh.width or 0).inches, Emu(sh.height or 0).inches
            if sh.name not in ("bg", "glow") and (x < -0.05 or y < -0.05 or x + w > SW + 0.05 or y + h > SH + 0.05):
                errs.append(f"{n:02d}장: 화면 밖 도형 '{sh.name}' ({x:.2f},{y:.2f},{w:.2f}x{h:.2f})")
            if sh.name.startswith("MISSING_ICON:"):
                errs.append(f"{n:02d}장: 없는 아이콘 {sh.name.split(':', 1)[1]}")
            if not sh.has_text_frame or not sh.text_frame.text.strip():
                continue
            chrome = sh.name.endswith("#chrome")
            for p in sh.text_frame.paragraphs:
                ptxt = "".join(r.text for r in p.runs).strip()
                if not ptxt:
                    continue
                for r in p.runs:
                    if r.text.strip() and r.font.size and r.font.size.pt < (MIN_CHROME if chrome else MIN_BODY):
                        errs.append(f"{n:02d}장: 작은 글씨 {r.font.size.pt}pt '{r.text.strip()[:30]}'")
                if not chrome:
                    lines.append(ptxt)
                    for b in BANNED:
                        if b in ptxt:
                            errs.append(f"{n:02d}장: 금지 문구 '{b}' in '{ptxt[:40]}'")
                    if re.search(r"[가-힣]", ptxt) and len(ptxt) > 4 and END_BAD.search(ptxt) \
                            and not ptxt.endswith(END_OK_WORDS) and not ptxt.startswith(("“", '"')):
                        warns.append(f"{n:02d}장: 문장형 끝맺음 '{ptxt[-20:]}' → 구절로 (예: '~진행', '~확인')")
            if not chrome and est_overflow(sh):
                warns.append(f"{n:02d}장: 글자가 상자보다 길어 보임 '{sh.text_frame.text.strip()[:30]}'")
        clicks = count_clicks(sl)
        total += clicks
        notes = sl.notes_slide.notes_text_frame.text if sl.has_notes_slide else ""
        if notes.count("▶") != clicks:
            errs.append(f"{n:02d}장: 대본 ▶ {notes.count('▶')}개, 클릭 {clicks}번")
        slide_text.append(f"## {n:02d}\n\n" + "\n".join(lines) + "\n")
    txt_path = out / "slide_text.md"
    txt_path.write_text("\n".join(slide_text), encoding="utf-8")

    print(f"{path.name}: {len(prs.slides)}장, 클릭 {total}번")
    for e in errs:
        print("  ✗", e)
    for w in warns:
        print("  △", w)
    if not errs and not warns:
        print("  구조 점검 통과")

    if "--no-prose" not in flags and PROSE.exists():
        for f in (txt_path, path.parent / "발표대본.md"):
            if f.exists():
                print(f"\n[korean-prose] {f.name}")
                r = subprocess.run([sys.executable, "-X", "utf8", str(PROSE), str(f)], capture_output=True, text=True,
                                   encoding="utf-8")
                print((r.stdout + r.stderr).strip())

    if "--render" in flags:
        png = out / "png"
        r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(HERE / "render.ps1"),
                            str(path), str(png)], capture_output=True, text=True)
        print("\n[render]", (r.stdout + r.stderr).strip())
        contact(png, out / "contact.png")
    return 1 if errs else 0


def contact(png_dir, dest, cols=4, w=480):
    from PIL import Image, ImageDraw
    files = sorted(Path(png_dir).glob("s*.png"))
    if not files:
        return
    h = int(w * 9 / 16)
    rows = ceil(len(files) / cols)
    sheet = Image.new("RGB", (cols * (w + 10) + 10, rows * (h + 34) + 10), (230, 232, 240))
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(files):
        im = Image.open(f).convert("RGB").resize((w, h))
        x, y = 10 + (i % cols) * (w + 10), 10 + (i // cols) * (h + 34)
        sheet.paste(im, (x, y))
        d.text((x, y + h + 6), f.stem, fill=(30, 30, 60))
    sheet.save(dest)
    print("[contact]", dest)


if __name__ == "__main__":
    sys.exit(main())
