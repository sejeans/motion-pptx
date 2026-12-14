# motion-pptx

클릭 애니메이션과 발표 대본이 들어간 PowerPoint 발표자료(.pptx)를 만드는 Claude Code 스킬입니다.
파랑보라 그라데이션 배경, Pretendard, 둥근 흰 카드, 3D 젤리 아이콘 157개를 포함합니다.

## 설치

```bash
git clone https://github.com/sejeans/motion-pptx ~/.claude/skills/motion-pptx
pip install python-pptx pillow
```

PNG 점검(`check_deck.py --render`)에는 Windows의 PowerPoint와 Pretendard 글꼴이 필요합니다.
사용법은 [SKILL.md](SKILL.md)를 참고합니다.
