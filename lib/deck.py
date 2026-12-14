"""motion-pptx 엔진: python-pptx로 파랑보라 카드 디자인의 애니메이션 덱을 만든다.

프로젝트의 build.py에서:
    import sys; sys.path.insert(0, r"<스킬>/lib")
    from deck import *
    init(out="발표.pptx", sections=["문제", "방법", "결과"], brand="Docbot", team="DATA TEAM")
    ... 슬라이드 작성 ...
    save()

좌표 단위는 인치, 캔버스 13.333 x 7.5 (16:9). 색은 C.BLUE 처럼 테마 객체로 쓴다(테마를 바꿔도 따라감).
"""
import os
import re
from pathlib import Path
from types import SimpleNamespace

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

import theme as _theme

SKILL = Path(__file__).resolve().parents[1]
LIB_ICONS = SKILL / "assets" / "icons"
LOGOS = SKILL / "assets" / "logos"

W, H = 13.333, 7.5
FONT = "Pretendard"
MONO = "Consolas"
MONO_EA = "Noto Sans KR"

MIN_SIZE = 14          # 본문 최소 글자 크기(pt). 이보다 작으면 경고, check_deck.py가 오류로 잡는다
CHROME_MIN = 10        # 흐름표, 쪽번호, 키커처럼 small=True로 허용한 글자의 하한
BANNED = ["출처", "클릭", "발췌", "다음 장", "줄바꿈", "참고:"]  # 화면에 쓰지 않는 진행 안내, 출처 문구

C = SimpleNamespace()   # 색 토큰. set_theme()이 채운다
_S = {}                 # 덱 상태


# ───────── 초기화와 테마 ─────────
def set_theme(name_or_dict="blue"):
    """테마 교체. 'blue'(기본, 파랑·보라) 또는 {'BLUE': '...', 'VIOLET': '...'}처럼 덮어쓸 색만 준다."""
    t = _theme.resolve(name_or_dict)
    C.__dict__.update(t)
    if _S.get("build"):
        _S["deco"] = _theme.make_backgrounds(t, _S["build"] / "deco")


def init(out, sections, brand="", team="", theme="blue", project=None):
    """out: 저장할 pptx 경로. sections: 상단 흐름표에 표시할 장 이름 목록(2~6자 명사).
    brand/team: 헤더 오른쪽 표시 (예: 'Docbot', 'DATA TEAM'). project: 프로젝트 폴더(기본: out의 폴더)."""
    out = Path(out).resolve()
    project = Path(project).resolve() if project else out.parent
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    _S.clear()
    _S.update(prs=prs, out=out, project=project, build=project / "_build", sections=list(sections),
              brand=brand, team=team, cur=None, anims={}, scripts={}, small=[], banned=[], icons_missing=set())
    _S["build"].mkdir(exist_ok=True)
    set_theme(theme)
    return prs


def prs():
    return _S["prs"]


# ───────── 기본 도구 ─────────
def rgb(h):
    return RGBColor.from_string(h)


def set_font(run, size, color=None, bold=False, mono=False, spc=None):
    f = run.font
    f.size = Pt(size)
    f.bold = bold
    f.color.rgb = rgb(color or C.INK)
    f.name = MONO if mono else FONT
    rpr = run._r.get_or_add_rPr()
    rpr.set("lang", "ko-KR")
    rpr.set("altLang", "en-US")
    if spc:
        rpr.set("spc", str(spc))
    for tag in ("a:ea", "a:cs"):
        el = rpr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rpr, qn(tag))
        el.set("typeface", MONO_EA if mono else FONT)


def _slide_no():
    return len(_S["prs"].slides)


def text(c, x, y, w, h, content, size=18, color=None, bold=False, align="l", anchor="t", mono=False,
         spacing=1.15, name=None, after=0, spc=None, small=False):
    """c: 슬라이드 또는 그룹. content: 문자열 | 문단 리스트. 문단 = 문자열 | [(글, {옵션}), ...].
    small=True는 흐름표, 쪽번호, 키커 같은 화면 장식에만 쓴다. 본문은 MIN_SIZE 이상."""
    tb = c.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    paras = content if isinstance(content, list) else [content]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        p.line_spacing = spacing
        p._p.get_or_add_pPr().set("eaLnBrk", "0")
        if after:
            p.space_after = Pt(after)
        runs = para if isinstance(para, list) else [(para, {})]
        for t, o in runs:
            r = p.add_run()
            r.text = t
            sz = o.get("size", size)
            set_font(r, sz, o.get("color", color), o.get("bold", bold), o.get("mono", mono), o.get("spc", spc))
            if t.strip():
                lim = CHROME_MIN if small else MIN_SIZE
                if sz < lim:
                    _S["small"].append((_slide_no(), sz, t[:40]))
                if not small:
                    for b in BANNED:
                        if b in t:
                            _S["banned"].append((_slide_no(), b, t[:40]))
    if small:
        tb.name = (tb.name or "") + "#chrome"
    return tb


def _alpha(clr_el, pct_opaque):
    a = etree.SubElement(clr_el, qn("a:alpha"))
    a.set("val", str(int(pct_opaque * 1000)))


def shadow(shape, blur=26, dist=6, opacity=12, color=None):
    spPr = shape._element.spPr
    eff = spPr.find(qn("a:effectLst"))
    if eff is None:
        eff = etree.SubElement(spPr, qn("a:effectLst"))
    for ch in list(eff):
        eff.remove(ch)
    sh = etree.SubElement(eff, qn("a:outerShdw"))
    for k, v in dict(blurRad=str(Pt(blur)), dist=str(Pt(dist)), dir="5400000", algn="t", rotWithShape="0").items():
        sh.set(k, v)
    clr = etree.SubElement(sh, qn("a:srgbClr"))
    clr.set("val", color or C.SHADOW)
    _alpha(clr, opacity)


def _fill(s, fill, grad, angle, opacity):
    if grad:
        s.fill.gradient()
        s.fill.gradient_angle = angle
        st = s.fill.gradient_stops
        st[0].position, st[1].position = 0.0, 1.0
        st[0].color.rgb, st[1].color.rgb = rgb(grad[0]), rgb(grad[1])
    elif fill:
        s.fill.solid()
        s.fill.fore_color.rgb = rgb(fill)
        if opacity is not None:
            _alpha(s.fill._xPr.find(qn("a:solidFill"))[0], opacity)
    else:
        s.fill.background()


def rbox(c, x, y, w, h, fill="FFFFFF", r=0.16, sh=True, grad=None, angle=0, opacity=None, name=None, line=None):
    """둥근 카드. 기본은 흰 카드 + 옅은 그림자 (기본 카드)"""
    s = c.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = min(0.5, r / min(w, h)) if r else 0
    _fill(s, fill, grad, angle, opacity)
    if line:
        s.line.color.rgb = rgb(line)
        s.line.width = Pt(1.25)
    else:
        s.line.fill.background()
    if sh:
        shadow(s)
    else:
        s.shadow.inherit = False
    if name:
        s.name = name
    return s


def rect(c, x, y, w, h, fill, name=None):
    """직각 사각형 (막대그래프 막대 등)"""
    s = c.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    _fill(s, fill, None, 0, None)
    s.line.fill.background()
    s.shadow.inherit = False
    if name:
        s.name = name
    return s


def circ(c, x, y, d, fill="FFFFFF", grad=None, angle=0, sh=False, name=None, opacity=None):
    s = c.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    _fill(s, fill, grad, angle, opacity)
    s.line.fill.background()
    if sh:
        shadow(s, blur=22, dist=5, opacity=14)
    else:
        s.shadow.inherit = False
    if name:
        s.name = name
    return s


def img(c, path, x, y, w=None, h=None, name=None):
    p = c.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w) if w else None, Inches(h) if h else None)
    if name:
        p.name = name
    return p


def icon_path(nm):
    """프로젝트 assets/icons → 스킬 라이브러리 순서로 찾는다"""
    for d in (_S["project"] / "assets" / "icons", LIB_ICONS):
        p = d / f"{nm}.png"
        if p.exists():
            return p
    _S["icons_missing"].add(nm)
    return None


def icon(c, nm, x, y, size, name=None):
    p = icon_path(nm)
    if p is None:  # 없는 아이콘은 회색 원으로 자리만 잡고 save()에서 목록을 알린다
        return circ(c, x, y, size, fill="E6E9F2", name=f"MISSING_ICON:{nm}")
    return img(c, p, x, y, size, size, name)


def logo(c, nm, x, y, size):
    for d in (_S["project"] / "assets" / "logos", LOGOS):
        p = d / f"{nm}.png"
        if p.exists():
            return img(c, p, x, y, size, size)
    raise FileNotFoundError(f"logo {nm}")


def icircle(c, nm, x, y, d, fill="FFFFFF", sh=True, ratio=0.6, name=None, grad=None):
    """흰 원 안의 아이콘 (기본 아이콘 배치)"""
    circ(c, x, y, d, fill=fill, sh=sh, grad=grad)
    k = d * ratio
    return icon(c, nm, x + (d - k) / 2, y + (d - k) / 2, k, name)


def line(c, x1, y1, x2, y2, color=None, w=1.75, dash=None, end=None):
    cn = c.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    cn.line.color.rgb = rgb(color or C.FAINT)
    cn.line.width = Pt(w)
    ln = cn.line._get_or_add_ln()
    if dash:
        d = etree.SubElement(ln, qn("a:prstDash"))
        d.set("val", dash)
    if end:
        t = etree.SubElement(ln, qn("a:tailEnd"))
        t.set("type", end)
        t.set("w", "med")
        t.set("len", "med")
    return cn


def pill(c, x, y, w, h, label, fill=None, color="FFFFFF", size=15, bold=True, mono=False, sh=False, grad=None):
    """알약 라벨. fill이 없으면 파랑→보라 그라데이션"""
    rbox(c, x, y, w, h, fill=fill, r=h / 2, sh=sh, grad=None if fill else (grad or (C.BLUE, C.VIOLET)))
    return text(c, x, y, w, h, label, size=size, color=color, bold=bold, align="c", anchor="m", mono=mono)


def band(c, x, y, w, h, runs, fill=None, size=18, icon_name=None):
    """아래쪽 결론 띠 (남색 알약 + 흰 글씨). runs: [(글, {옵션}), ...]"""
    fill = fill or C.INK
    rbox(c, x, y, w, h, fill=fill, r=min(h / 2, 0.3), sh=True)
    tx = x + 0.45
    if icon_name:
        icon(c, icon_name, x + 0.35, y + (h - 0.5) / 2, 0.5)
        tx = x + 1.05
    return text(c, tx, y, w - (tx - x) - 0.3, h, [runs], size=size, color="FFFFFF" if fill == C.INK else C.INK,
                anchor="m", align="c" if not icon_name else "l")


def grp(s):
    """그룹: 함께 나타날 도형 묶음. 애니메이션 대상 단위"""
    return s.shapes.add_group_shape()


# ───────── 애니메이션 ─────────
# 한 단계(step) = 클릭 한 번. 단계 안의 동작(act)은 클릭 뒤 t ms에 시작한다 (한 문장 동안 이어서 나오는 움직임).
# act = (kind, shape, t, dur, opt)  kind: in | out | dim | move
#   in/out fx: fade, up(살짝 올라오며), wipe_l(왼쪽부터), wipe_r, wipe_d(아래에서 위로), wipe_u, pop(작게 시작해 커짐)
#   dim: 투명도 opt(0~1)로 흐리게 (지금 설명하는 것에 집중)
#   move: 지금 위치에서 (dx, dy) 인치만큼 이동 (같은 물체가 옮겨 가는 것을 보여 줌)
def _L(x):
    return x if isinstance(x, list) else [x]


def IN(shapes, fx="fade", t=0, dur=500):
    return [("in", sh, t, dur, fx) for sh in _L(shapes)]


def OUT(shapes, fx="fade", t=0, dur=300):
    return [("out", sh, t, dur, fx) for sh in _L(shapes)]


def DIM(shapes, op=0.3, t=0):
    return [("dim", sh, t, 1, op) for sh in _L(shapes)]


def UNDIM(shapes, t=0):
    return DIM(shapes, 1.0, t)


def MOVE(shape, dx, dy=0.0, t=0, dur=700):
    return [("move", shape, t, dur, (dx, dy))]


def SEQ(shapes, fx="fade", t=0, gap=250, dur=450):
    """여러 도형을 gap ms 간격으로 차례로 (같은 동작의 반복은 클릭을 늘리지 않는다)"""
    return [("in", sh, t + k * gap, dur, fx) for k, sh in enumerate(_L(shapes))]


def click(s, *acts, auto=False):
    """한 클릭 단계 추가. auto=True면 장이 열리자마자 저절로 실행 (첫 단계에만)"""
    flat = [a for x in acts for a in (x if isinstance(x, list) else [x])]
    _S["anims"].setdefault(s.slide_id, []).append({"acts": flat, "auto": auto})


def steps(s, *groups, fx="fade"):
    """클릭마다 한 묶음씩 나타남"""
    for g in groups:
        click(s, IN(g, fx))


def steps_swap(s, *groups):
    """클릭마다 한 묶음만 보이게: k번째 클릭에 groups[k]가 나타나고 groups[k-1]은 사라짐"""
    for k, g in enumerate(groups):
        click(s, IN(g), OUT(groups[k - 1]) if k else [])


def steps_focus(s, *groups, fx="up", op=0.35):
    """클릭마다 새 묶음이 나오고 앞 묶음은 흐려짐 (지금 말하는 것만 선명하게)"""
    for k, g in enumerate(groups):
        click(s, IN(g, fx), DIM(groups[k - 1], op) if k else [])


# ───────── 슬라이드 뼈대 ─────────
def new_slide(bg="bg_light", script=None):
    """script: 이 장의 발표 대본. 클릭하는 자리마다 ▶ 를 넣는다 (▶ 개수 = 클릭 수).
    화면에는 나오지 않고 슬라이드 노트와 발표대본.md로 나간다."""
    s = _S["prs"].slides.add_slide(_S["prs"].slide_layouts[6])
    img(s, _S["deco"][bg], 0, 0, W, H, "bg")
    _S["scripts"][s.slide_id] = script or ""
    return s


def T(title):
    """제목: 문자열 또는 [(글, 색)] → 문단 run"""
    if isinstance(title, str):
        return [[(title, {})]]
    return [[(t, {"color": col}) for t, col in title]]


def flow_bar(s):
    """좌상단 흐름표: 지금 장은 굵은 파랑, 지난 장은 회색, 남은 장은 흐리게"""
    secs, cur = _S["sections"], _S["cur"]
    if not secs:
        return
    runs = []
    for i, nm in enumerate(secs):
        if cur is None:
            col, b = C.FAINT, False
        elif i == cur:
            col, b = C.BLUE, True
        else:
            col, b = (C.MUTED if i < cur else C.FAINT), False
        runs.append((f"{i + 1:02d} {nm}", {"color": col, "bold": b}))
        if i < len(secs) - 1:
            runs.append(("   ", {}))
    text(s, 0.6, 0.3, 10.0, 0.3, [runs], size=10.5, small=True, name="flowbar")


def page_no(s):
    text(s, 12.1, 7.08, 0.65, 0.25, f"{_slide_no():02d}", size=10, color=C.MUTED, align="r", small=True)


def header(s, kicker, title):
    """본문 장 머리: 흐름표, 브랜드, 영문 키커, 큰 제목(강조어는 파랑). 출처 줄은 두지 않는다."""
    flow_bar(s)
    if _S["brand"] or _S["team"]:
        text(s, 10.7, 0.3, 2.05, 0.3, [[(_S["brand"], {"bold": True, "color": C.BLUE}),
                                        (("  " + _S["team"]) if _S["team"] else "", {"color": C.MUTED})]],
             size=10.5, align="r", small=True)
    text(s, 0.8, 0.72, 11.73, 0.35, kicker.upper(), size=13, color=C.BLUE, bold=True, align="c", spc=150, small=True)
    text(s, 0.8, 1.02, 11.73, 0.75, T(title), size=34, bold=True, align="c", name="title")
    page_no(s)


def section(num_or_idx, name=None, icon_name="bulb", script=None):
    """섹션 표지. num_or_idx: 1부터 세는 장 번호. name을 생략하면 sections에서 가져온다."""
    i = int(num_or_idx) - 1
    _S["cur"] = i
    name = name or _S["sections"][i]
    s = new_slide("bg_section", script)
    label = (_S["brand"].upper() + "  " if _S["brand"] else "") + "PRESENTATION"
    text(s, 0.95, 0.75, 6, 0.4, label, size=12, color=C.ON_DARK_SUB, bold=True, spc=200, small=True)
    text(s, 0.9, 1.9, 5, 2.0, f"{i + 1:02d}", size=130, bold=True, color="FFFFFF")
    text(s, 0.95, 4.15, 8, 1.0, name, size=48, bold=True, color="FFFFFF")
    img(s, _S["deco"]["glow"], 7.2, 0.6, 6.2, 6.2, name="glow")
    icon(s, icon_name, 8.45, 1.85, 3.7)
    return s


def no_section():
    """흐름표를 모두 흐리게 (표지, 목차, 마무리)"""
    _S["cur"] = None


# ───────── 애니메이션 XML ─────────
PNS = "http://schemas.openxmlformats.org/presentationml/2006/main"
FILTER = {"fade": "fade", "wipe_l": "wipe(left)", "wipe_r": "wipe(right)", "wipe_d": "wipe(down)", "wipe_u": "wipe(up)"}
PRESET = {"fade": (10, 0), "up": (42, 0), "wipe_l": (22, 8), "wipe_r": (22, 2), "wipe_d": (22, 4), "wipe_u": (22, 1),
          "pop": (53, 16)}


def _tgt(spid):
    return f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'


def _vis(ids, spid, val, delay=0):
    return (f'<p:set><p:cBhvr><p:cTn id="{next(ids)}" dur="1" fill="hold"><p:stCondLst><p:cond delay="{delay}"/>'
            f'</p:stCondLst></p:cTn>{_tgt(spid)}<p:attrNameLst><p:attrName>style.visibility</p:attrName>'
            f'</p:attrNameLst></p:cBhvr><p:to><p:strVal val="{val}"/></p:to></p:set>')


def _anim(ids, spid, attr, a, b, dur):
    return (f'<p:anim calcmode="lin" valueType="num"><p:cBhvr><p:cTn id="{next(ids)}" dur="{dur}" fill="hold"/>'
            f'{_tgt(spid)}<p:attrNameLst><p:attrName>{attr}</p:attrName></p:attrNameLst></p:cBhvr><p:tavLst>'
            f'<p:tav tm="0"><p:val><p:strVal val="{a}"/></p:val></p:tav><p:tav tm="100000"><p:val>'
            f'<p:strVal val="{b}"/></p:val></p:tav></p:tavLst></p:anim>')


def _effect(ids, filt, spid, dur, out=False):
    return (f'<p:animEffect transition="{"out" if out else "in"}" filter="{filt}"><p:cBhvr><p:cTn id="{next(ids)}" '
            f'dur="{dur}"/>{_tgt(spid)}</p:cBhvr></p:animEffect>')


def _act_xml(ids, act, node):
    kind, sh, _t, dur, opt = act
    spid = sh.shape_id
    eid = next(ids)
    head = '<p:par><p:cTn id="{}" presetID="{}" presetClass="{}" presetSubtype="{}" {}grpId="{}" nodeType="{}">' \
           '<p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
    tail = '</p:childTnLst></p:cTn></p:par>'
    if kind == "in":
        pid, sub = PRESET[opt]
        body = _vis(ids, spid, "visible")
        if opt == "up":
            body += _effect(ids, "fade", spid, dur) + _anim(ids, spid, "ppt_y", "#ppt_y+0.04", "#ppt_y", dur)
        elif opt == "pop":
            body += (_anim(ids, spid, "ppt_w", "#ppt_w*0.3", "#ppt_w", dur)
                     + _anim(ids, spid, "ppt_h", "#ppt_h*0.3", "#ppt_h", dur) + _effect(ids, "fade", spid, dur))
        else:
            body += _effect(ids, FILTER[opt], spid, dur)
        return head.format(eid, pid, "entr", sub, 'fill="hold" decel="100000" ' if opt in ("up", "pop") else
                           'fill="hold" ', 0, node) + body + tail
    if kind == "out":
        pid, sub = PRESET[opt if opt in FILTER else "fade"]
        body = _effect(ids, FILTER.get(opt, "fade"), spid, dur, out=True) + _vis(ids, spid, "hidden", dur - 1)
        return head.format(eid, pid, "exit", sub, 'fill="hold" ', 1, node) + body + tail
    if kind == "dim":
        body = (f'<p:set><p:cBhvr><p:cTn id="{next(ids)}" dur="indefinite"/>{_tgt(spid)}<p:attrNameLst>'
                f'<p:attrName>style.opacity</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="{opt}"/>'
                f'</p:to></p:set><p:animEffect filter="image" prLst="opacity: {opt}"><p:cBhvr rctx="IE">'
                f'<p:cTn id="{next(ids)}" dur="indefinite"/>{_tgt(spid)}</p:cBhvr></p:animEffect>')
        return head.format(eid, 9, "emph", 0, "", 2, node) + body + tail
    if kind == "move":
        dx, dy = opt[0] / W, opt[1] / H
        body = (f'<p:animMotion origin="layout" path="M 0 0 L {dx:.4f} {dy:.4f} E" pathEditMode="relative" '
                f'ptsTypes="AA"><p:cBhvr><p:cTn id="{next(ids)}" dur="{dur}" fill="hold"/>{_tgt(spid)}'
                f'<p:attrNameLst><p:attrName>ppt_x</p:attrName><p:attrName>ppt_y</p:attrName></p:attrNameLst>'
                f'</p:cBhvr></p:animMotion>')
        return head.format(eid, 0, "path", 0, 'accel="30000" decel="50000" fill="hold" ', 3, node) + body + tail
    raise ValueError(kind)


def _timing_xml(steps_):
    ids = iter(range(3, 100000))
    clicks = []
    for st in steps_:
        o = next(ids)
        by_t = {}
        for a in st["acts"]:
            by_t.setdefault(a[2], []).append(a)
        inner = []
        for t in sorted(by_t):
            i = next(ids)
            effs = []
            for k, a in enumerate(by_t[t]):
                if k:
                    node = "withEffect"
                elif t == 0:
                    node = "afterEffect" if st["auto"] else "clickEffect"
                else:
                    node = "afterEffect"
                effs.append(_act_xml(ids, a, node))
            inner.append(f'<p:par><p:cTn id="{i}" fill="hold"><p:stCondLst><p:cond delay="{t}"/></p:stCondLst>'
                         f'<p:childTnLst>{"".join(effs)}</p:childTnLst></p:cTn></p:par>')
        cond = '<p:cond delay="indefinite"/>' + ('<p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond>'
                                                   if st["auto"] and not clicks else '')
        clicks.append(f'<p:par><p:cTn id="{o}" fill="hold"><p:stCondLst>{cond}</p:stCondLst>'
                      f'<p:childTnLst>{"".join(inner)}</p:childTnLst></p:cTn></p:par>')
    return (f'<p:timing xmlns:p="{PNS}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot">'
            f'<p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq">'
            f'<p:childTnLst>{"".join(clicks)}</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0">'
            f'<p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0">'
            f'<p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par>'
            f'</p:tnLst></p:timing>')


# ───────── 저장 ─────────
def _slide_title(sl):
    for sh in sl.shapes:
        if sh.name == "title" and sh.has_text_frame:
            return sh.text_frame.text
    texts = [sh.text_frame.text for sh in sl.shapes if sh.has_text_frame and sh.text_frame.text.strip()
             and not sh.name.endswith("#chrome")]
    return max(texts, key=len) if texts else ""


def save(script_md="발표대본.md"):
    """전환(페이드)과 클릭 애니메이션을 넣고 저장. 노트에 대본을 넣고 발표대본.md를 만든다."""
    p = _S["prs"]
    md = [f"# 발표 대본\n\n*▶ 는 클릭하는 자리. 슬라이드 노트에도 같은 대본이 들어 있다.*\n"]
    problems = []
    total_clicks = 0
    for n, sl in enumerate(p.slides, 1):
        sld = sl._element
        anchor = sld.find(qn("p:clrMapOvr"))
        if anchor is None:
            anchor = sld.find(qn("p:cSld"))
        tr = etree.fromstring(f'<p:transition xmlns:p="{PNS}" spd="med"><p:fade/></p:transition>')
        anchor.addnext(tr)
        seq = [st for st in _S["anims"].get(sl.slide_id, []) if st["acts"]]
        if seq:
            tr.addnext(etree.fromstring(_timing_xml(seq)))
        n_clicks = len([st for st in seq if not st["auto"]])
        total_clicks += n_clicks
        script = _S["scripts"].get(sl.slide_id, "")
        n_marks = script.count("▶")
        if n_marks != n_clicks:
            problems.append(f"{n:02d}장: 대본 ▶ {n_marks}개, 클릭 {n_clicks}번")
        if script:
            sl.notes_slide.notes_text_frame.text = script
        md.append(f"## {n:02d}. {_slide_title(sl)}\n\n{script.strip() or '(대본 없음)'}\n")
    p.save(_S["out"])
    (_S["out"].parent / script_md).write_text("\n".join(md), encoding="utf-8")
    print(f"saved {_S['out']}  slides={len(p.slides)}  clicks={total_clicks}")
    for sn, sz, t in _S["small"]:
        problems.append(f"{sn:02d}장: 작은 글씨 {sz}pt '{t}'")
    for sn, b, t in _S["banned"]:
        problems.append(f"{sn:02d}장: 화면 금지 문구 '{b}' in '{t}'")
    if _S["icons_missing"]:
        problems.append("라이브러리에 없는 아이콘: " + " ".join(sorted(_S["icons_missing"]))
                        + "  → scripts/icons.py와 references/icons.md 절차로 생성")
    for pr in problems:
        print("  !", pr)
    return problems


__all__ = [n for n in dir() if not n.startswith("_") or n in ("_S",)] + ["_fill"]
