# 아이콘 만들기 (Higgsfield)

라이브러리: `assets/icons/` 157개, 512px 투명 PNG, 알파 영역이 한 변의 87.5%를 채운다. 이름과 설명은 `_index.tsv`.

## 1. 없는 것 찾기

```bash
python -X utf8 ~/.claude/skills/motion-pptx/scripts/icons.py list | grep -i <뜻>
python -X utf8 ~/.claude/skills/motion-pptx/scripts/icons.py find 이름1 이름2 ...
```

비슷한 아이콘으로 뜻이 통하면 새로 만들지 않는다. 만들 목록과 예상 크레딧(GPT Image 2.6, medium, 1k 기준 1장 1크레딧)을 사용자에게 보여 주고 승인을 받는다. `balance`로 잔액도 함께 알린다.

## 2. 참조 이미지 올리기

스타일을 맞추려고 라이브러리 아이콘 3장(`assets/icons/bulb.png`, `shield.png`, `robot.png`)을 참조로 쓴다.
`media_upload` → 받은 URL로 curl PUT → `media_confirm` 순서로 올리고, 받은 media id는 같은 세션에서 재사용한다.
PUT에는 서명된 헤더가 있어 `-H "If-None-Match: *"`를 꼭 붙인다.

```bash
curl -X PUT -H "Content-Type: image/png" -H "If-None-Match: *" --data-binary @bulb.png "<upload_url>"
```

## 3. 생성

`generate_image_batch`, 모델 `gpt_image_2_6`, quality `medium`, resolution `1k`, aspect `1:1`, `background: transparent`, 참조 이미지 3장. 같은 설정은 `estimate_image_cost`가 준 quote_ref로 묶고 항목마다 prompt만 바꾼다.

프롬프트 (subject만 바꾼다):

```
A single 3D icon of <subject>. Match the reference icons exactly in style: glossy translucent
jelly material, soft periwinkle blue and lavender violet palette with white highlights, rounded
puffy shapes, soft studio lighting, front view, centered, fills about 80% of the frame.
Transparent background, no shadow on ground, no text, no letters, no numbers.
```

- 동시 작업은 8개까지. 9개 이상이면 8개씩 나눠 보내고 `jobs_wait`(timeout 15초 이하)로 기다린다.
- 'Rate limit reached'가 나면 실패한 항목만 다시 보낸다.
- MCP 연결이 끊기면 ToolSearch로 도구를 다시 불러오고, 받아 둔 job id로 `jobs_wait`를 이어서 부른다.

## 4. 내려받고 정리

결과 URL을 `assets/icons_raw/<이름>.png`로 내려받는다 (여러 개면 background로 curl).

```bash
python -X utf8 ~/.claude/skills/motion-pptx/scripts/icons.py finalize 이름1 이름2   # 잘라서 512px로
python -X utf8 ~/.claude/skills/motion-pptx/scripts/icons.py sheet 이름1 이름2      # _check/icons_sheet.png
```

- sheet를 Read로 열어 기존 아이콘과 재질, 색, 크기가 맞는지 본다. 글자가 들어갔거나 배경이 남은 것만 다시 만든다.
- `_index.tsv`에 `이름<TAB>영문 설명` 줄을 더한다.
- 끝나면 `assets/icons_raw/`를 지운다 (원본 1024px는 용량이 크다).
- 한 프로젝트에서만 쓸 아이콘은 라이브러리 대신 `<프로젝트>/assets/icons/`에 둔다.
