# 뉴스RV 운영 절차 (Claude용)

블로그: https://pinkmanlab.com/ (main 브랜치 루트가 곧 공개 사이트)
보관함(Claude Docs): https://claude.ai/artifact/M8UNLhBmub3gCzFUxLGsDN (slug a301d87d-eea9-4232-b1c4-c67eff25f87d, 본문 노드 87f4fc92-bb42)

불편 접수창구는 `voice/` 폴더(pinkmanlab.com/voice, 데이터는 Supabase)다. 뉴스 글 작업에서는 건드리지 않는다. voice.pinkmanlab.com(Bulpyeon 저장소)은 이 주소로 보내는 안내만 한다.

전관 회전문 아카이브는 `archive/` 폴더(pinkmanlab.com/archive)다. 2026-12-28 choisangmogi-tech/revolving-door-kr 에서 옮겨 왔다. 뉴스 글 작업에서는 건드리지 않는다. 티스토리 글 목록은 `archive/index.html`의 `<!-- tistory:` 줄 아래에 사용자가 알려 준 제목·링크로 직접 추가한다(티스토리가 자동 읽기를 막아 두어 자동 수집은 하지 않는다).

## 원칙
- (2026-12-27 사용자 승인) 글은 **허락을 묻지 않고 바로 게시**한다. `draft/YYYY-MM-DD` 브랜치에서 만들고 확인을 마친 뒤 main에 병합한다. 확인에 실패한 글은 게시하지 않고 알린다.
- 이 결정은 글(카드·노트·주간 글) 게시에만 해당한다. 디자인, 도구, 운영 절차를 바꿀 때는 먼저 사용자에게 묻는다.
- 매번 최근 7일에 빠진 날짜(카드는 매일, 노트는 평일)가 있는지 보고 함께 채운다. 뒤늦게 쓴 글에는 그 사실을 적는다.
- 사용자가 게시된 글의 일부를 빼라고 하면(예: "오밀희 빼") 해당 부분을 지우고 다시 게시한다.
- 방송 노트: 요약은 새 문장으로, 주장은 말한 사람의 것으로 표시, 불분명한 받아쓰기·인명·수치는 뺀다. 가사 금지. 개인 계좌·종목·건강 처치 권유 금지.

## 운영 방향 (2026-12-24 사용자 결정)
- 아침에 따로 받던 '뉴스 카드 레터' 알림은 중단하고 이 블로그로 대신한다. 아침 브리핑 캔버스는 더 갱신되지 않으므로 카드는 저녁 초안 작업이 직접 만든다.
- 매일 **뉴스 카드**(`cards/`), 평일 **노트**(`notes/`), 토요일 **이번 주 뉴스RV**(`weekly/`, 한 주의 흐름 하나와 사용자의 관점).
- **'제시핑크맨의 생각'은 사용자가 직접 말한 내용만** 문장을 다듬어 넣는다. 절대 지어내지 않는다. 말이 없으면 그 칸 없이 둔다.

## 초안 만들기
0. 뉴스 카드(매일): 뉴스를 직접 조사해 5~7건을 카드로 쓴다. `cards/` 의 가장 최근 파일을 본떠 본문을 만들고
   `<x-dc><div class="wrap">` 와 `</div></x-dc>` 로 감싼 원본 파일을 저장소 밖에 저장한 뒤
   `python3 -I tools/rvlib.py card <원본파일> YYYY-MM-DD "제목" "첫 화면용 짧은 요약"`, 이어서 `python3 -I tools/rvlib.py index` 를 실행한다.
   - 본문 순서: header(`YYYY.MM.DD 요일 · 서울 저녁판`, h1은 `뉴스 카드 레터` 그대로 쓰면 제목으로 바뀐다) → oneline(오늘의 한 줄) → ticker(주요 지표) → article.card 5~7개(각각 직접 그린 SVG) → footer.
   - nav, 이전/다음 글, AI 안내문은 넣지 않는다(스크립트가 붙인다). 제목은 12~20자, 요약은 80자 안팎 두 문장.
1. 이번 주 뉴스RV(토요일): 한 주(월~토)를 관통하는 흐름 **하나**를 고른다. 뉴스 여러 개를 나열하지 않는다. 사실은 WebSearch로 찾고 WebFetch로 원문을 확인한 것만 쓴다.
   `weekly/YYYY-MM-DD.json` 작성 → `python3 -I tools/mkweekly.py weekly/YYYY-MM-DD.json` (나중에 의견을 넣을 수 있게 이 파일도 커밋한다. 형식은 tools/mkweekly.py 상단 참고).
   - 구성: 한 주의 흐름 3~5칸 / 소제목 2~4개(무엇이 달라졌나, 왜 그런가, 엇갈리는 해석) / 한 주 지표 / 앞으로 볼 것 / 출처. 본문 900~1,500자.
   - 정치 이슈는 입장이 다른 매체를 함께 확인해 양쪽을 나란히 쓰고, 해석에는 누구의 해석인지 밝힌다.
   - 의견을 받으면 spec 의 comment 에 넣고 다시 실행한다. 같은 주(월~일)의 주간 글이 이미 있으면 새로 만들지 않고 그 글을 갱신한다.
2. 노트(평일): https://humblefactory.co.kr/category/transcript/ 에서 그날 전문 글을 찾아 WebFetch로 코너별 요약 → spec.json 작성 → `python3 -I tools/mknote.py spec.json` (형식은 tools/mknote.py 상단 참고). 전문이 없는 코너는 만들지 않고 안내문에 적는다. 여유가 되면 다른 언론이 같은 사안을 어떻게 봤는지 `note` 칸에 한 단락 붙인다(출처 확인한 것만).
3. 노트·주간 글 스크립트는 news.html(뉴스RV 첫 화면)과 index.html(Pinkman Lab 대문, 틀은 tools/home_tpl.html)과 sitemap.xml 을 자동 갱신하고, 모든 글의 상단·공유 미리보기·이전/다음 링크를 맞춘다(그래서 다른 날짜 글도 함께 바뀐다. 모두 커밋한다). 병합 때 news.html, index.html 이나 이전/다음 링크가 충돌하면 한쪽을 고른 뒤 `python3 -I tools/rvlib.py index` 를 다시 실행한다. 스크린샷으로 모양을 확인한 뒤 `draft/…` 브랜치로 push. 노트의 spec.json 은 커밋하지 않는다.

## 게시 (확인이 끝나면 바로)
1. `git checkout main && git pull && git merge --no-ff draft/…` (또는 필요한 파일만 체크아웃) → `git push origin main`.
2. 보관함 문서 맨 위(제목·목차 바로 아래)에 날짜 섹션을 최신순으로 추가: 카드·주간 글은 5줄 요약과 링크, 노트는 코너별 요약. Claude Docs 가이드(topic.index, topic.editing)를 읽고 문서를 먼저 read.
3. 사용자에게 공개 주소와 반영 시차(1~2분)를 알린다.
