# 뉴스RV 운영 절차 (Claude용)

블로그: https://pinkman-droid.github.io/news-blog/ (main 브랜치 루트가 곧 공개 사이트)
보관함(Claude Docs): https://claude.ai/artifact/M8UNLhBmub3gCzFUxLGsDN (slug a301d87d-eea9-4232-b1c4-c67eff25f87d, 본문 노드 87f4fc92-bb42)

## 원칙
- 초안은 `draft/YYYY-MM-DD` 브랜치에만 올린다. **main에는 사용자가 "올려"라고 한 뒤에만** 병합한다.
- 사용자가 일부를 빼라고 하면(예: "오밀희 빼고 올려") 해당 부분을 지운 뒤 병합한다.
- 방송 노트: 요약은 새 문장으로, 주장은 말한 사람의 것으로 표시, 불분명한 받아쓰기·인명·수치는 뺀다. 가사 금지. 개인 계좌·종목·건강 처치 권유 금지.

## 운영 방향 (2026-12-24 사용자 결정)
- 매일 받던 '뉴스 카드 레터'는 중단하고 이 블로그로 대신한다. `cards/` 는 지난 기록으로만 두고 새로 만들지 않는다.
- 블로그는 요약이 아니라 "그래서 어떻게 보나"를 다룬다: 주 1편 **이번 주 뉴스RV**(`weekly/`) + 평일 **뉴스공장 노트**(`notes/`).
- **'제시핑크맨의 생각'은 사용자가 직접 말한 내용만** 문장을 다듬어 넣는다. 절대 지어내지 않는다. 말이 없으면 그 칸 없이 둔다.

## 초안 만들기
1. 이번 주 뉴스RV(토요일): 한 주(월~토)를 관통하는 흐름 **하나**를 고른다. 뉴스 여러 개를 나열하지 않는다. 사실은 WebSearch로 찾고 WebFetch로 원문을 확인한 것만 쓴다.
   spec.json 작성 → `python3 -I tools/mkweekly.py spec.json` (형식은 tools/mkweekly.py 상단 참고).
   - 구성: 한 주의 흐름 3~5칸 / 소제목 2~4개(무엇이 달라졌나, 왜 그런가, 엇갈리는 해석) / 한 주 지표 / 앞으로 볼 것 / 출처. 본문 900~1,500자.
   - 정치 이슈는 입장이 다른 매체를 함께 확인해 양쪽을 나란히 쓰고, 해석에는 누구의 해석인지 밝힌다.
   - 의견을 받으면 spec 의 comment 에 넣고 다시 실행한다. 같은 주(월~일)의 주간 글이 이미 있으면 새로 만들지 않고 그 글을 갱신한다.
2. 노트(평일): https://humblefactory.co.kr/category/transcript/ 에서 그날 전문 글을 찾아 WebFetch로 코너별 요약 → spec.json 작성 → `python3 -I tools/mknote.py spec.json` (형식은 tools/mknote.py 상단 참고). 전문이 없는 코너는 만들지 않고 안내문에 적는다. 여유가 되면 다른 언론이 같은 사안을 어떻게 봤는지 `note` 칸에 한 단락 붙인다(출처 확인한 것만).
3. 두 스크립트 모두 index.html 을 자동 갱신하고, 모든 글의 상단·공유 미리보기·이전/다음 링크를 맞춘다(그래서 다른 날짜 글도 함께 바뀐다. 모두 커밋한다). 병합 때 index.html 이나 이전/다음 링크가 충돌하면 한쪽을 고른 뒤 `python3 -I tools/rvlib.py index` 를 다시 실행한다. 스크린샷으로 모양을 확인한 뒤 `draft/…` 브랜치로 push. spec.json 은 커밋하지 않는다.

## 게시 ("올려")
1. `git checkout main && git pull && git merge --no-ff draft/…` (또는 필요한 파일만 체크아웃) → `git push origin main`.
2. 보관함 문서 맨 위(제목·목차 바로 아래)에 날짜 섹션을 최신순으로 추가: 주간 글은 5줄 요약과 링크, 노트는 코너별 요약. Claude Docs 가이드(topic.index, topic.editing)를 읽고 문서를 먼저 read.
3. 사용자에게 공개 주소와 반영 시차(1~2분)를 알린다.
