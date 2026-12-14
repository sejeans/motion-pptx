---
name: motion-pptx
description: 클릭 애니메이션이 들어간 PowerPoint 발표자료(.pptx)를 만든다. 파랑보라 그라데이션 배경, Pretendard, 둥근 흰 카드, 3D 젤리 아이콘, 좌상단 흐름표, 남색 결론 띠 디자인에 클릭 한 번에 말 한 마디 분량의 모션을 넣고, 장마다 발표 대본(노트와 발표대본.md)을 함께 만든다. 사용자가 "pptx", "파워포인트", "애니메이션 ppt"를 말할 때만 사용한다. HTML 슬라이드나 영상은 motion-explainer, 취업 포트폴리오는 portfolio-deck을 쓴다.
---

# motion-pptx

실제 발표에 쓴 45장짜리 덱의 디자인과 엔진을 일반화한 스킬이다. 동작 원칙(한 장 한 메시지, ▶ 하나 = 클릭 하나, 의미에 맞는 움직임)은 motion-explainer에서 가져왔다.

```
lib/theme.py      색 토큰, 테마 프리셋(blue 기본, green, orange, red, mono), 배경 PNG 생성
lib/deck.py       도형, 글자, 아이콘, 애니메이션 DSL, 머리/섹션/저장
lib/parts.py      장 단위 부품: cover, agenda, closing, timeline, flow, bar_compare,
                  card_grid, process_band, stairs, code_panel, two_cards, big_number
assets/icons/     3D 젤리 아이콘 157개 (512px, 투명 배경), _index.tsv = 이름과 설명
scripts/icons.py  find / list / sheet / finalize (아이콘 라이브러리 관리)
scripts/check_deck.py  자동 점검 + --render 로 PNG 내보내기
scripts/render.ps1     PowerPoint COM으로 장별 PNG, 글꼴 포함 사본
templates/build_example.py  12장짜리 예시 (모든 부품 사용)
references/  design.md, motion.md, writing.md, icons.md
```

## 작업 순서

### 1. 자료를 읽고 흐름표를 만든 뒤 확인을 받는다

자료(보고서, 코드, 이전 발표, 메모)를 읽고 아래 표를 사용자에게 보여 준다. 승인 전에는 build.py를 쓰지 않는다.

| id | 장 | 한 줄 메시지 | 부품과 움직임 | 클릭 | 아이콘 |
|---|---|---|---|---|---|
| s04 | 01 아이디어 | 매주 반복된 스크립트 작성 | timeline, 카드 차례로 | 5 | repeat, wrench |

- 한 장에 메시지 하나. 메시지가 두 개면 장을 분리한다.
- 부품과 움직임은 `references/motion.md`의 의미 지도에서 선택한다.
- 클릭 수는 그 장에서 말할 문장 수와 같다. 한 장 3~6번이 적당하다.

### 2. 아이콘을 확인하고 없는 것만 만든다

```bash
python -X utf8 ~/.claude/skills/motion-pptx/scripts/icons.py list          # 이름과 설명
python -X utf8 ~/.claude/skills/motion-pptx/scripts/icons.py find repeat wrench foo   # 없는 이름만 출력
```

- 라이브러리 아이콘으로 뜻이 통하면 그것을 쓴다. 새로 만드는 것은 표에 꼭 필요한데 없는 것만이다.
- 새 아이콘은 Higgsfield로 만든다. 절차, 프롬프트, 비용은 `references/icons.md`. 생성 전에 개수와 예상 크레딧을 사용자에게 알린다.
- 프로젝트 전용 아이콘(로고 등)은 `<프로젝트>/assets/icons/`에 두면 라이브러리보다 먼저 쓰인다.

### 3. build.py를 쓴다

`templates/build_example.py`를 프로젝트 폴더에 복사해 수정한다. 구조는 다음과 같다.

```python
sys.path.insert(0, str(Path.home() / ".claude" / "skills" / "motion-pptx" / "lib"))
from deck import *
from parts import *
init(out=HERE / "발표.pptx", brand="Docbot", team="DATA TEAM",
     sections=["문제", "대안 비교", "구조", "운영"], theme="blue")
s = new_slide(script="… ▶ … ▶ …")      # ▶ 개수 = 이 장의 클릭 수
header(s, "PROBLEM 1", [("매주 반복된 ", C.INK), ("스크립트 작성", C.BLUE)])
timeline(s, [...], conclusion=[...])     # 부품이 클릭을 넣는다
save()                                   # pptx + 노트 + 발표대본.md + 문제 출력
```

- 부품이 맞지 않는 장은 `rbox`, `icircle`, `text`, `band`, `grp`로 직접 그리고 `click`, `steps`, `steps_focus`로 움직임을 준다 (`references/motion.md`).
- 색은 `C.BLUE`처럼 토큰으로만 쓴다. 사용자가 색을 요청하면 `init(theme="green")` 또는 `theme={"BLUE": "...", "VIOLET": "..."}`.
- 출처는 장마다 달지 않는다. 필요하면 마지막 참고 장 하나에 모으거나 대본에서 말한다.

### 4. 점검하고 PNG를 직접 본다

```bash
python -X utf8 build.py
python -X utf8 ~/.claude/skills/motion-pptx/scripts/check_deck.py 발표.pptx --render
```

- 오류(작은 글자, 금지 문구, ▶와 클릭 수 불일치, 화면 밖 도형, 없는 아이콘)는 모두 수정한다.
- 경고(문장형 끝맺음, 넘침 추정)는 PNG를 보고 판단한다.
- `_check/contact.png`와 `_check/png/sNN.png`를 Read로 열어 겹침, 잘림, 줄바꿈 위치를 확인한다. PNG는 모든 도형이 보이는 최종 상태이므로, 나중에 사라지는 패널이 다른 도형 위에 보이는 것은 정상이다.

### 5. 문장 규칙을 적용한다

`korean-prose` 스킬을 로드하고 `references/writing.md`를 따른다.
- 화면 글자: 구절로 끝낸다 ("API 발표 진행", "주문 전송 차단"). '~다', '~임', '~함'으로 끝내지 않는다.
- 대본(노트, 발표대본.md): 말하는 "~습니다"체.
- check_deck.py가 `_check/slide_text.md`와 `발표대본.md`에 korean-prose check.py를 돌린다. 0이 아닌 값은 수정하고 재실행한다.

### 6. 넘긴다

전달할 것: pptx 경로, 발표대본.md 경로, 장 수와 클릭 수, 사용자가 확인해야 할 숫자와 고유명사 목록, 새로 만든 아이콘과 쓴 크레딧. 글꼴이 없는 PC에서 열 경우를 위해 `render.ps1 <pptx> <폴더> embed`로 글꼴 포함 사본을 만들 수 있다고 알린다.

## 하지 않는 것

- 14pt 미만 본문 글자, 장마다 붙는 출처 줄, "다음 클릭: 결과" 같은 진행 안내, "(발췌)" 같은 꼬리표
- 한 장에 메시지 두 개, 클릭 없이 한꺼번에 다 보이는 본문 장
- 의미 없는 움직임 (회전, 튕김, 날아 들어오기)
- 사용자 확인 없이 Higgsfield 크레딧 사용
