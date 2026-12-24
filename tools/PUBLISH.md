# 뉴스RV 운영 절차 (Claude용)

블로그: https://pinkman-droid.github.io/news-blog/ (main 브랜치 루트가 곧 공개 사이트)
보관함(Claude Docs): https://claude.ai/artifact/M8UNLhBmub3gCzFUxLGsDN (slug a301d87d-eea9-4232-b1c4-c67eff25f87d, 본문 노드 87f4fc92-bb42)

## 원칙
- 초안은 `draft/YYYY-MM-DD` 브랜치에만 올린다. **main에는 사용자가 "올려"라고 한 뒤에만** 병합한다.
- 사용자가 일부를 빼라고 하면(예: "오밀희 빼고 올려") 해당 부분을 지운 뒤 병합한다.
- 방송 노트: 요약은 새 문장으로, 주장은 말한 사람의 것으로 표시, 불분명한 받아쓰기·인명·수치는 뺀다. 가사 금지. 개인 계좌·종목·건강 처치 권유 금지.

## 초안 만들기
1. 카드: 아침 브리핑 캔버스(slug cfee641e-c37e-4f80-be36-ea84dd348f53)의 `project/YYYY-MM-DD.dc.html` 을 read_file(paths)로 받아
   `python3 -I tools/rvlib.py card <받은파일> YYYY-MM-DD "제목" "첫 화면용 짧은 요약"`
   - 제목은 첫 화면과 글 페이지의 큰 제목으로 쓴다. 요약은 80자 안팎 두 문장. 카드 내용에 있는 사실만 쓴다. 빼면 "오늘의 한 줄"이 잘려서 나온다.
2. 노트(평일): https://humblefactory.co.kr/category/transcript/ 에서 그날 전문 글을 찾아 WebFetch로 코너별 요약 → spec.json 작성 → `python3 -I tools/mknote.py spec.json` (형식은 tools/mknote.py 상단 참고). 전문이 없는 코너는 만들지 않고 안내문에 적는다.
3. 두 스크립트 모두 index.html 을 자동 갱신하고, 모든 글의 상단·카톡 미리보기·이전/다음 링크를 맞춘다(그래서 다른 날짜 글도 함께 바뀐다. 모두 커밋한다). 병합 때 index.html 이나 이전/다음 링크가 충돌하면 한쪽을 고른 뒤 `python3 -I tools/rvlib.py index` 를 다시 실행한다. 스크린샷으로 모양을 확인한 뒤 `draft/…` 브랜치로 push.

## 게시 ("올려")
1. `git checkout main && git pull && git merge --no-ff draft/…` (또는 필요한 파일만 체크아웃) → `git push origin main`.
2. 보관함 문서 맨 위(제목·목차 바로 아래)에 날짜 섹션을 최신순으로 추가: 카드는 5줄 요약과 링크, 노트는 코너별 요약. Claude Docs 가이드(topic.index, topic.editing)를 읽고 문서를 먼저 read.
3. 사용자에게 공개 주소와 반영 시차(1~2분)를 알린다.
