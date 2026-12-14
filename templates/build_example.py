"""예시 덱: 가상의 사내 문서 검색 도우미 'Docbot' 발표 (13장, 모든 부품 사용).
실행: python build.py  →  example.pptx, 발표대본.md
프로젝트 폴더에 build.py로 복사해 내용을 수정해서 쓴다.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / ".claude" / "skills" / "motion-pptx" / "lib"))
from deck import *          # noqa: E402,F403
from parts import *         # noqa: E402,F403

HERE = Path(__file__).resolve().parent
init(out=HERE / "example.pptx", brand="Docbot", team="DATA TEAM",
     sections=["문제", "대안 비교", "구조와 검색 흐름", "운영과 확장"])

# 표지
cover("Docbot", subtitle=[[("사내 문서 검색 ", {"color": C.INK}), ("AI 도우미", {"color": C.BLUE})]],
      tagline="Find answers, not files", event="사내 업무 개선 과제 발표",
      people="데이터팀   홍길동, 김영희", date="2026.12.01", hero="robot",
      script="안녕하세요, 데이터팀 홍길동입니다. 질문 한 번으로 사내 규정과 보고서에서 근거 문서를 찾아 주는 Docbot을 소개하겠습니다.")

# 목차
s, cards = agenda(["bulb", "puzzle", "gear", "wrench"],
                  script="문제, 대안 비교, 구조와 검색 흐름, 운영과 확장 순서로 발표하겠습니다.")

# 01 문제
section(1, icon_name="bulb", script="매주 반복된 문서 검색 업무에서 출발했습니다.")

s = new_slide(script="팀원들은 매주 같은 종류의 문서를 반복해서 찾았습니다. "
                     "▶ 월요일에는 주간 보고 양식, ▶ 수요일에는 규정 개정 이력, ▶ 금요일에는 고객 문의 답변 자료를 검색했습니다. "
                     "▶ 분기 말에는 감사 자료를 별도로 정리했습니다. "
                     "▶ 그래서 질문 한 번으로 근거 문서를 찾는 공통 도구가 필요했습니다.")
header(s, "PROBLEM", [("매주 반복된 ", C.INK), ("문서 검색", C.BLUE)])
timeline(s, [("repeat", "월요일", "주간 보고 양식 검색"),
             ("repeat", "수요일", "규정 개정 이력 확인"),
             ("repeat", "금요일", "고객 문의 답변 자료 수집"),
             ("wrench", "분기 말", "감사 자료 일괄 정리")],
         conclusion=[("필요한 것  ", {"color": C.SKY, "bold": True}),
                     ("질문 한 번으로 근거 문서를 찾는 검색 도구", {"bold": True})])

s = new_slide(script="▶ 사용자가 자연어로 질문하면 ▶ AI 에이전트가 질문을 해석하고 ▶ Docbot 검색 명령을 실행합니다. "
                     "▶ Docbot은 사내 문서 저장소에서 관련 문서를 조회합니다. ▶ 근거 문서가 돌아오면 AI가 사람에게 답변합니다. "
                     "▶ 대상은 문서 1,200건이고 사내망에서만 동작합니다.")
header(s, "WHAT WE DID", [("Docbot: ", C.BLUE), ("근거를 찾아 주는 검색 도우미", C.INK)])
flow(s, [("person", "사람", "“출장비 한도가 얼마야?”"),
         ("robot", "AI 에이전트", "질문 해석, 답변 작성"),
         ("magnifier", "*Docbot", "docbot search 출장비"),
         ("server", "문서 저장소", "규정, 보고서, 회의록")],
     back_label="근거 문서 → AI 답변", chips=["문서 1,200건", "검색 명령 5개", "사내망 전용"])

# 02 대안 비교
section(2, icon_name="puzzle", script="문서를 찾는 세 가지 방식을 비교했습니다.")

s = new_slide(script="같은 질문 60개를 3회씩, 총 180건으로 평가했습니다. "
                     "▶ 정답 건수는 Docbot 168건, 키워드 검색 121건, LLM 단독 답변 94건입니다. "
                     "▶ Docbot이 틀린 12건은 개정 전 규정을 인용한 3건과 표 안의 숫자를 누락한 9건입니다.")
header(s, "RESULT", [("세 방식 ", C.INK), ("정확도 비교", C.BLUE)])
bar_compare(s, "정답 건수 (180건 중)", [("Docbot", 168), ("키워드 검색", 121), ("LLM 단독", 94)], total=180, unit="건",
            side=("Docbot 오답 12건", [("q12 × 3회", "개정 전 규정 인용"), ("q47 × 9회", "표 안의 숫자 누락")]))

# 03 구조와 검색 흐름
section(3, icon_name="gear", script="질문이 어떤 단계를 거쳐 답변이 되는지 설명하겠습니다.")

s = new_slide(script="▶ 사용자가 질문하면 ▶ search 명령이 관련 문서 5건을 조회합니다. "
                     "▶ 조회 결과에서 문서 번호와 쪽 번호를 정리합니다. "
                     "▶ 결과에는 질문, 조회 건수, 근거 문서 번호, 쪽 번호가 들어 있습니다. "
                     "▶ 열람 권한이 없는 문서는 이 단계에서 제외하고 ▶ 남은 근거와 함께 답변합니다.")
header(s, "SEARCH FLOW", [("검색 흐름 ", C.INK), ("조회, 권한 확인, 답변", C.BLUE)])
band_, stages = process_band(s, [("speech", "사용자 질문", "“출장비 한도 알려줘”"),
                                 ("magnifier", "search", "관련 문서 5건 조회"),
                                 ("clipboard", "근거 정리", "문서 번호와 쪽 표시"),
                                 ("key", "*권한 확인", "열람 권한 없는 문서 제외"),
                                 ("rocket", "answer", "근거와 함께 답변")], anim=False)
result = code_panel(s, [("{", None, False),
                        ('  "ok": true,', "조회 성공", False),
                        ('  "query": "출장비 한도",', "사용자 질문", False),
                        ('  "hits": 5,', "조회 건수", False),
                        ('  "doc_id": "REG-2026-014",', "근거 문서 번호", True),
                        ('  "page": 7', "근거 쪽 번호", True),
                        ("}", None, False)], y=2.0)
click(s, IN(band_, "wipe_l", dur=900), auto=True)
click(s, IN(stages[0], "up"))
click(s, IN(stages[1], "up"))
click(s, IN(stages[2], "up"))
click(s, IN(result, "up"))
click(s, OUT(result), IN(stages[3], "up", t=300))
click(s, IN(stages[4], "up"))

s = new_slide(script="목표는 AI가 틀리지 않는 것이 아니라 근거 없는 답변이 사용자에게 전달되지 않는 것입니다. "
                     "▶ 첫째, 열람 권한이 없는 문서는 검색 대상에서 제외합니다. ▶ 둘째, 답변 문장과 근거 문서를 대조합니다. "
                     "▶ 셋째, 규정 관련 답변에는 담당 부서 확인 표시를 붙입니다. ▶ 넷째, 개정 이력을 조회해 최신본만 인용합니다.")
header(s, "SAFETY", [("4단계 ", C.BLUE), ("안전장치", C.INK)])
stairs(s, [("stop", "권한 차단", "열람 권한 없는 문서는 검색 대상에서 제외"),
           ("magnifier", "근거 대조", "답변 문장과 근거 문서 대조"),
           ("key", "담당자 확인", "규정 답변에 담당 부서 확인 표시"),
           ("stopwatch", "최신본 확인", "개정 이력 조회 후 최신본만 인용")])

# 04 운영과 확장
section(4, icon_name="wrench", script="현재 운영 범위를 설명하겠습니다.")

s = new_slide(script="▶ 현재 검색 대상은 문서 1,200건이고 평균 응답 시간은 4초입니다. "
                     "색인은 매일 한 번 갱신하고, 근거 문서가 없으면 답변하지 않습니다.")
header(s, "OPERATION", [("운영 ", C.INK), ("범위", C.BLUE)])
card_grid(s, [("package", "검색 대상", "1,200건"), ("barchart", "평균 응답", "4초"), ("calendar", "색인 갱신", "매일 1회"),
              ("money", "월 운영 비용", "12만 원"), ("warning", "근거 부재 시", "답변 거부"),
              ("shield", "사용 환경", "사내망 전용")])

# 마무리
closing("AI가 답하고\nDocbot이 근거 제시", sub="모델이 바뀌어도 같은 검색 규칙 적용", hero="shield",
        script="AI는 답변을 작성하고, 근거 문서 조회와 권한 확인은 Docbot이 정해진 규칙대로 수행합니다. 감사합니다.")

save()
