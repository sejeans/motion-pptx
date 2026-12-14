"""자주 쓰는 장 구성. 발표 덱에서 반복되는 배치를 함수로 만든 것.

각 함수는 도형 묶음(그룹)을 돌려주고, anim=True면 기본 클릭 순서까지 등록한다.
기본 순서가 맞지 않으면 anim=False로 만들고 돌려받은 그룹으로 click()을 직접 쓴다.
모든 글자는 MIN_SIZE(14pt) 이상. 설명은 화면이 아니라 대본으로 보낸다.
"""
from deck import (C, IN, OUT, DIM, MOVE, SEQ, W, H, band, circ, click, grp, header, icircle, icon, img, line, new_slide,
                  no_section, pill, rbox, rect, steps, text, _S)


# ───────── 표지, 목차, 마무리 ─────────
def cover(title, subtitle="", tagline="", event="", people="", date="", hero="robot", side_icons=("chartup", "locked", "keyboard"),
          script=None):
    """표지: 왼쪽 큰 제목, 오른쪽 빛 번짐 위 큰 아이콘과 작은 아이콘 3개"""
    no_section()
    s = new_slide(script=script)
    if _S["brand"]:
        text(s, 0.6, 0.32, 4, 0.3, [[(_S["brand"], {"bold": True, "color": C.BLUE})]], size=11, small=True)
    if event:
        pill(s, 0.9, 1.15, max(3.2, 0.2 * len(event) + 1.2), 0.5, event, fill="FFFFFF", color=C.BLUE, size=14, sh=True)
    big = len(title) <= 6
    text(s, 0.82, 1.75, 7.4, 2.1, title, size=150 if big else 54, bold=True, anchor="b" if not big else "t")
    if subtitle:
        text(s, 0.9, 4.15, 7.4, 0.6, subtitle if isinstance(subtitle, list) else [[(subtitle, {"color": C.BLUE})]],
             size=28, bold=True, spacing=1.2)
    if tagline:
        text(s, 0.9, 4.85, 7.4, 0.45, tagline, size=18, bold=True, color=C.VIOLET)
    if people:
        text(s, 0.9, 5.7, 7, 0.4, people, size=16, color=C.BODY)
    if date:
        text(s, 0.9, 6.1, 7, 0.4, date, size=14, color=C.MUTED)
    img(s, _S["deco"]["glow"], 6.9, 0.4, 6.6, 6.6, name="glow")
    icon(s, hero, 8.3, 1.55, 3.8)
    for nm, (x, y, d) in zip(side_icons, [(11.45, 1.05, 1.2), (7.85, 4.85, 1.1), (11.55, 4.85, 1.25)]):
        icon(s, nm, x, y, d)
    return s


def agenda(icons, script=None):
    """목차: 장 번호, 아이콘, 장 이름 카드. icons: sections와 같은 순서의 아이콘 이름"""
    no_section()
    s = new_slide(script=script)
    header(s, "INDEX", "목차")
    secs = _S["sections"]
    n = len(secs)
    per_row = 4 if n > 4 else n
    cards = []
    for i, (nm, ic) in enumerate(zip(secs, icons)):
        row, col = divmod(i, per_row)
        in_row = min(per_row, n - row * per_row)
        x0 = (W - (in_row * 2.7 + (in_row - 1) * 0.22)) / 2
        x, y = x0 + col * 2.92, 2.05 + row * 2.3
        g = grp(s)
        rbox(g, x, y, 2.7, 2.0)
        text(g, x + 0.35, y + 0.35, 1.2, 0.5, f"{i + 1:02d}", size=24, color=C.BLUE)
        icon(g, ic, x + 1.75, y + 0.3, 0.7)
        text(g, x + 0.35, y + 1.2, 2.2, 0.5, nm, size=17, bold=True)
        cards.append(g)
    return s, cards


def closing(headline, sub="", hero="robot", script=None):
    """마무리 장: 한 줄 결론과 큰 아이콘"""
    no_section()
    s = new_slide("bg_section", script)
    text(s, 0.9, 2.3, 7.4, 1.6, headline, size=44, bold=True, color="FFFFFF", spacing=1.15)
    if sub:
        text(s, 0.95, 4.1, 7.0, 0.8, sub, size=20, color=C.ON_DARK_SUB)
    img(s, _S["deco"]["glow"], 7.2, 0.6, 6.2, 6.2, name="glow")
    icon(s, hero, 8.45, 1.85, 3.7)
    return s


# ───────── 본문 구성 ─────────
def timeline(s, items, conclusion=None, anim=True):
    """가로 타임라인. items: [(아이콘, 시점, 한 줄 설명)] 2~5개. 카드가 축 위아래로 번갈아 놓인다.
    움직임: 축이 왼쪽부터 그려짐(자동) → 클릭마다 카드 하나 → 결론 띠"""
    n = len(items)
    axis = line(s, 0.9, 4.1, 12.45, 4.1, color=C.SKY, w=3, end="triangle")
    step = 11.0 / n
    gs = []
    for i, (ic, when, desc) in enumerate(items):
        g = grp(s)
        cx = 0.9 + step * (i + 0.5)
        up = i % 2 == 0
        cy = 2.05 if up else 4.75
        circ(g, cx - 0.2, 3.9, 0.4, grad=(C.BLUE, C.VIOLET))
        circ(g, cx - 0.09, 4.01, 0.18, fill="FFFFFF")
        line(g, cx, 3.55 if up else 4.3, cx, 3.88 if up else 4.75, color=C.SKY, w=1.5)
        rbox(g, cx - 1.5, cy, 3.0, 1.5)
        icircle(g, ic, cx - 1.3, cy + 0.33, 0.85, fill=C.TINT, sh=False)
        text(g, cx - 0.3, cy + 0.2, 1.75, 0.45, when, size=20, bold=True, color=C.BLUE)
        text(g, cx - 0.3, cy + 0.68, 1.75, 0.75, desc, size=14, color=C.BODY, spacing=1.15)
        gs.append(g)
    gb = None
    if conclusion:
        gb = grp(s)
        band(gb, 3.2, 6.35, 6.93, 0.7, conclusion if isinstance(conclusion, list) else [(conclusion, {"bold": True})])
    if anim:
        click(s, IN(axis, "wipe_l", dur=900), auto=True)
        steps(s, *gs, fx="up")
        if gb:
            click(s, IN(gb, "up"))
    return axis, gs, gb


def flow(s, nodes, back_label=None, chips=None, anim=True):
    """왼쪽에서 오른쪽으로 전달되는 흐름. nodes: [(아이콘, 이름, 한 줄)] 2~5개. 강조할 노드는 이름 앞에 '*'.
    back_label: 돌아오는 화살표 위 라벨 (예: '결과 → 답변'). chips: 아래 요약 알약 [글, ...]
    움직임: 첫 노드 등장 → 클릭마다 화살표가 그려지고 다음 노드 → 돌아오는 길 → 요약"""
    n = len(nodes)
    gap = 11.6 / n
    gs, arrows = [], [None]
    for i, (ic, nm, sub) in enumerate(nodes):
        hl = nm.startswith("*")
        nm = nm.lstrip("*")
        g = grp(s)
        cx = 0.9 + gap * (i + 0.5)
        if hl:
            circ(g, cx - 0.95, 2.05, 1.9, grad=(C.BLUE, C.VIOLET), sh=True)
            icircle(g, ic, cx - 0.82, 2.18, 1.64, sh=False)
        else:
            icircle(g, ic, cx - 0.85, 2.15, 1.7)
        text(g, cx - 1.4, 4.1, 2.8, 0.45, nm, size=20, bold=True, align="c", color=C.BLUE if hl else C.INK)
        text(g, cx - 1.4, 4.6, 2.8, 0.7, sub, size=15, color=C.BODY, align="c", spacing=1.15)
        gs.append(g)
        if i:
            arrows.append(line(s, cx - gap + 1.02, 3.0, cx - 1.02, 3.0, color=C.SKY, w=2, dash="dash", end="triangle"))
    gr = None
    if back_label:
        gr = grp(s)
        x0, x1 = 0.9 + gap * 0.5, 0.9 + gap * (n - 0.5)
        line(gr, x1, 5.68, x0, 5.68, color=C.VIOLET, w=2, dash="dash", end="triangle")
        w = max(2.6, 0.2 * len(back_label) + 1.0)
        pill(gr, (x0 + x1) / 2 - w / 2, 5.43, w, 0.5, back_label, fill=C.TINTV, color=C.VIOLET, size=15)
    cs = []
    if chips:
        ws = [max(1.8, 0.2 * len(c) + 0.9) for c in chips]
        x = (W - sum(ws) - 0.3 * (len(ws) - 1)) / 2
        for c, w in zip(chips, ws):
            g = grp(s)
            pill(g, x, 6.3, w, 0.5, c, fill="FFFFFF", color=C.BLUE, size=15, sh=True)
            cs.append(g)
            x += w + 0.3
    if anim:
        click(s, IN(gs[0], "pop"))
        for i in range(1, n):
            click(s, IN(arrows[i], "wipe_l", dur=400), IN(gs[i], "pop", t=350))
        if gr:
            click(s, IN(gr, "wipe_r", dur=900))
        if cs:
            click(s, SEQ(cs, "up", gap=200))
    return gs, arrows, gr, cs


def bar_compare(s, label, items, total=None, unit="", side=None, anim=True):
    """세로 막대 비교. items: [(이름, 값)], 첫 항목이 주인공(강조색). total: 막대 높이 기준값(기본 최댓값).
    side: 오른쪽 카드 (pill 제목, [(태그, 한 줄)] 목록) 또는 None.
    움직임: 막대가 차례로 아래에서 자라고 값이 튀어나옴(한 클릭) → 오른쪽 카드 → 카드 항목"""
    full = side is None
    cw = 11.43 if full else 7.55
    rbox(s, 0.95, 2.15, cw, 4.6)
    pw = max(3.0, 0.2 * len(label) + 1.4)
    pill(s, 0.95 + cw / 2 - pw / 2, 1.9, pw, 0.5, label, size=15, sh=True)
    base_y, top_h = 6.0, 3.0
    total = total or max(v for _, v in items)
    line(s, 1.45, base_y, 0.95 + cw - 0.5, base_y, color=C.FAINT, w=1.25)
    bars, labs = [], []
    n = len(items)
    slot = (cw - 1.0) / n
    for i, (nm, v) in enumerate(items):
        cx = 1.45 + slot * (i + 0.5)
        hgt = top_h * v / total
        bw = min(1.3, slot * 0.6)
        bars.append(rect(s, cx - bw / 2, base_y - hgt, bw, hgt, C.BLUE if i == 0 else C.GRAY_BAR))
        vs = f"{v:,}{unit}" if isinstance(v, int) else f"{v}{unit}"
        labs.append(text(s, cx - 1.0, base_y - hgt - 0.55, 2.0, 0.5, vs, size=22, bold=True, align="c"))
        text(s, cx - 1.1, base_y + 0.12, 2.2, 0.4, nm, size=16, align="c", bold=i == 0,
             color=C.BLUE if i == 0 else C.INK)
    grow = [a for i in range(n) for a in IN(bars[i], "wipe_d", t=i * 450, dur=700) + IN(labs[i], "pop", t=i * 450 + 600, dur=300)]
    g2, rows = None, []
    if side:
        title, entries = side
        g2 = grp(s)
        rbox(g2, 8.85, 2.15, 3.53, 4.6)
        pill(g2, 8.85 + 3.53 / 2 - 1.25, 1.9, 2.5, 0.5, title, size=15)
        for k, (tag, body) in enumerate(entries):
            f = grp(s)
            y = 2.7 + k * 1.3
            pill(f, 9.1, y, 1.6, 0.38, tag, fill=C.AMBER_T, color=C.AMBER, size=14)
            text(f, 9.1, y + 0.48, 3.1, 0.7, body, size=15, bold=True, spacing=1.15)
            rows.append(f)
    if anim:
        click(s, grow)
        if g2:
            click(s, IN(g2), SEQ(rows, "up", t=200, gap=500))
    return bars, labs, g2, rows


def card_grid(s, cards, cols=3, top=2.05, anim=True, fx="up"):
    """아이콘 + 라벨 + 큰 값 카드 격자. cards: [(아이콘, 라벨, 값)]. 한도, 지표, 기능 요약에 쓴다.
    움직임: 클릭 한 번에 카드가 차례로(SEQ)"""
    rows = (len(cards) + cols - 1) // cols
    cw = (11.43 - (cols - 1) * 0.27) / cols
    ch = min(1.55, (4.6 - (rows - 1) * 0.25) / rows)
    gs = []
    for i, (ic, k, v) in enumerate(cards):
        x, y = 0.95 + (i % cols) * (cw + 0.27), top + (i // cols) * (ch + 0.25)
        g = grp(s)
        rbox(g, x, y, cw, ch)
        icircle(g, ic, x + 0.3, y + (ch - 0.85) / 2, 0.85, fill=C.TINT, sh=False)
        text(g, x + 1.35, y + ch / 2 - 0.5, cw - 1.5, 0.35, k, size=15, color=C.MUTED)
        text(g, x + 1.35, y + ch / 2 - 0.12, cw - 1.5, 0.6, v, size=22 if len(v) < 10 else 17, bold=True, spacing=1.1)
        gs.append(g)
    if anim:
        click(s, SEQ(gs, fx, gap=180))
    return gs


def process_band(s, stages, anim=True):
    """그라데이션 띠 위의 단계. stages: [(아이콘, 이름, 한 줄)] 3~6개, 강조 단계는 이름 앞 '*'.
    움직임: 띠가 왼쪽부터 그려짐(자동) → 클릭마다 단계 하나"""
    n = len(stages)
    bandsh = rbox(s, 0.75, 3.55, 11.83, 1.2, grad=(C.BLUE, C.VIOLET), r=0.6)
    gs = []
    for i, (ic, nm, bd) in enumerate(stages):
        hl = nm.startswith("*")
        nm = nm.lstrip("*")
        g = grp(s)
        cx = 0.75 + 11.83 * (i + 0.5) / n
        icircle(g, ic, cx - 0.55, 2.05, 1.1, fill=C.AMBER_T if hl else "FFFFFF")
        text(g, cx - 1.1, 3.63, 2.2, 0.4, f"{i + 1:02d}", size=14, bold=True, color=C.ON_DARK_SUB, align="c")
        text(g, cx - 1.15, 4.0, 2.3, 0.5, nm, size=19, bold=True, color="FFE08A" if hl else "FFFFFF", align="c")
        text(g, cx - 1.15, 4.95, 2.3, 0.8, bd, size=14, color=C.AMBER if hl else C.BODY, bold=hl, align="c", spacing=1.2)
        gs.append(g)
    if anim:
        click(s, IN(bandsh, "wipe_l", dur=900), auto=True)
        steps(s, *gs, fx="up")
    return bandsh, gs


def stairs(s, items, anim=True):
    """계단형 단계 (낮은 칸 → 높은 칸). items: [(아이콘, 이름, 한 줄)] 3~5개. 단계가 쌓일수록 강해지는 안전장치, 성숙도에 쓴다.
    움직임: 클릭마다 한 칸이 아래에서 올라옴"""
    n = len(items)
    cw = (11.43 - (n - 1) * 0.2) / n
    grads = [("D5E0FF", "C2D2FF"), ("98AEFF", "8199FF"), ("5F79F7", "4D63E8"), ("34449F", "24307A"), ("24307A", "1A2140")]
    if C.BLUE != "4D6BFE":
        grads = [(C.TINT, C.TINTV), (C.SKY, C.SKY), (C.BLUE, C.BLUE), (C.NAVY, C.NAVY), (C.INK, C.INK)]
    gs = []
    for i, (ic, hd, bd) in enumerate(items):
        g = grp(s)
        x = 0.95 + i * (cw + 0.2)
        hgt = 1.25 + i * (1.8 / max(1, n - 1))
        top = 6.75 - hgt
        dark = i > 0
        tcol = "FFFFFF" if dark else C.NAVY
        rbox(g, x, top, cw, hgt, grad=grads[min(i, 4)], angle=90, r=0.14)
        circ(g, x + cw - 0.72, top + 0.2, 0.55, fill="FFFFFF", opacity=85)
        icon(g, ic, x + cw - 0.64, top + 0.28, 0.39)
        text(g, x + 0.25, top + hgt - 0.55, cw - 0.4, 0.4, hd, size=18, bold=True, color=tcol)
        text(g, x, top - 1.35, cw, 0.4, f"{i + 1}. {hd}", size=16, bold=True, color=C.NAVY)
        text(g, x, top - 0.95, cw - 0.1, 0.85, bd, size=14, color=C.BODY, spacing=1.2)
        gs.append(g)
    if anim:
        steps(s, *gs, fx="wipe_d")
    return gs


def code_panel(s, lines, x=2.35, y=1.75, w=8.63, overlay=True, anim=False):
    """어두운 코드 패널. lines: [(코드 한 줄, 오른쪽 풀이 또는 None, 강조 여부)].
    overlay=True면 흰 반투명 막을 깔아 뒤 화면을 흐리게 한 위에 띄운다. 캡션(출처, 발췌 표시)은 넣지 않는다.
    보통 anim=False로 받아서 click(s, IN(g, 'up')) / OUT(g)로 직접 띄우고 내린다."""
    g = grp(s)
    if overlay:
        rbox(g, 0, 0, W, H, fill="FFFFFF", r=0, sh=False, opacity=88)
    lh = 0.36
    h = 0.5 + lh * len(lines)
    rbox(g, x, y, w, h, fill="1E2547")
    for k, (code, note, key) in enumerate(lines):
        yy = y + 0.25 + k * lh
        text(g, x + 0.3, yy, w * 0.6, lh, code, size=14, mono=True, color="FFC864" if key else "E6EAFF", bold=key,
             anchor="m")
        if note:
            text(g, x + w * 0.62, yy, w * 0.36, lh, note, size=14, color="FFC864" if key else "9AA6D6", bold=key,
                 anchor="m")
    if anim:
        click(s, IN(g, "up"))
    return g


def two_cards(s, left, right, anim=True):
    """좌우 비교 카드. left/right: (제목, 아이콘, [항목, ...], 강조 여부).
    움직임: 왼쪽 카드 → 오른쪽 카드(항목이 차례로)"""
    gs = []
    for i, (title, ic, items, hl) in enumerate((left, right)):
        g = grp(s)
        x = 0.95 + i * 5.85
        rbox(g, x, 2.0, 5.58, 4.7, line=C.BLUE if hl else None)
        icircle(g, ic, x + 0.35, 2.3, 0.9, fill=C.TINT if hl else "F1F2F6", sh=False)
        text(g, x + 1.45, 2.3, 3.9, 0.9, title, size=22, bold=True, color=C.BLUE if hl else C.INK, anchor="m")
        for k, it in enumerate(items):
            yy = 3.55 + k * 0.72
            circ(g, x + 0.45, yy + 0.13, 0.16, fill=C.BLUE if hl else C.MUTED)
            text(g, x + 0.8, yy, 4.5, 0.6, it, size=17, color=C.INK if hl else C.BODY, spacing=1.15)
        gs.append(g)
    if anim:
        click(s, IN(gs[0], "up"))
        click(s, IN(gs[1], "up"), DIM(gs[0], 0.55))
    return gs


def big_number(s, value, label, icon_name=None, x=None, anim=True):
    """한 장에 숫자 하나. 결론 숫자를 크게 보여 줄 때"""
    g = grp(s)
    cx = W / 2 if x is None else x
    if icon_name:
        icircle(g, icon_name, cx - 0.7, 2.05, 1.4)
    text(g, cx - 4, 3.55, 8, 1.6, value, size=88, bold=True, color=C.BLUE, align="c")
    text(g, cx - 4, 5.2, 8, 0.6, label, size=22, color=C.BODY, align="c")
    if anim:
        click(s, IN(g, "pop"))
    return g
