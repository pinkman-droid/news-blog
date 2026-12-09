"""뉴스RV 공용 도구: 페이지 틀, 카드 변환, 목록 갱신. 저장소 루트에서 실행.

사용법
  python3 -I tools/rvlib.py card  <캔버스.dc.html> <YYYY-MM-DD> "<목록에 보일 제목>"
  python3 -I tools/rvlib.py index          # cards/, notes/ 의 메타를 읽어 index.html 재생성
뉴스공장 노트는 notes/YYYY-MM-DD.html 을 직접 쓰되, page()와 meta('note', ...)를 쓰면 목록에 자동 반영된다.
"""
import html
import pathlib
import re
import sys

FONT = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Gothic+A1:wght@500;700;800&amp;family=IBM+Plex+Sans+KR:wght@400;500;600&amp;family=IBM+Plex+Mono:wght@400;500&amp;display=swap">'
SITE = "제시핑크맨의 뉴스RV"
NAV = '<nav class="top"><a href="../index.html">← ' + SITE + '</a></nav>\n'
AI_CARD = '<p class="notice">AI(Claude)가 공개 기사를 바탕으로 정리한 글입니다. 오류가 있을 수 있으니 중요한 내용은 출처 원문을 확인해 주세요. 투자 권유가 아닙니다.</p>'


def meta(kind, date, title):
    t = html.escape(title, quote=True)
    return f'<meta name="rv-kind" content="{kind}"><meta name="rv-date" content="{date}"><meta name="rv-title" content="{t}">\n'


def page(title, root, body, meta_tags="", suffix=True):
    full = f"{title} | {SITE}" if suffix else title
    return (
        '<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
        f"{meta_tags}<title>{full}</title>\n{FONT}\n"
        f'<link rel="stylesheet" href="{root}assets/style.css">\n</head>\n<body>\n<div class="wrap">\n{body}\n</div>\n</body>\n</html>\n'
    )


def make_card(src_path, date, title):
    """아침 브리핑 캔버스(.dc.html) -> cards/DATE.html"""
    src = pathlib.Path(src_path).read_text()
    start = src.index('<div class="wrap">') + len('<div class="wrap">')
    body = src[start:src.index('</x-dc>')]
    body = body[:body.rindex('</footer>') + len('</footer>')].replace('viewbox=', 'viewBox=')
    out = pathlib.Path('cards') / f'{date}.html'
    out.write_text(page(f'뉴스 카드 · {date.replace("-", ".")}', '../', NAV + body + "\n" + AI_CARD, meta('card', date, title)))
    return out


def _items(kind):
    rows = []
    for p in pathlib.Path(kind).glob('*.html'):
        t = p.read_text()
        d = re.search(r'name="rv-date" content="([^"]+)"', t)
        ti = re.search(r'name="rv-title" content="([^"]*)"', t)
        if d and ti:
            rows.append((d.group(1), html.unescape(ti.group(1)), f'{kind}/{p.name}'))
    return sorted(rows, reverse=True)


def make_index():
    def item(href, date, title):
        return (f'<a class="card item" href="{href}"><div class="inner"><span class="date">{date.replace("-", ".")}</span>'
                f'<h3>{html.escape(title)}</h3></div></a>')
    idx = ("<header><div class=\"date\">JESSE PINKMAN'S NEWS RV</div><h1>🚐 " + SITE + "</h1>"
           "<p>뉴스를 싣고 달리는 작은 이동식 편집국</p></header>\n")
    for kind, head in (('cards', '📰 뉴스 카드'), ('notes', '🎙️ 뉴스공장 노트')):
        idx += f'<h2 class="sec">{head}</h2>\n' + "\n".join(item(h, d, t) for d, t, h in _items(kind)) + "\n"
    idx += '<p class="notice">이 블로그의 글은 AI(Claude)의 도움으로 작성합니다. 방송 노트의 주장은 해당 출연자의 것입니다.</p>'
    pathlib.Path('index.html').write_text(page(SITE, '', idx, suffix=False))


if __name__ == '__main__':
    if sys.argv[1] == 'card':
        print(make_card(sys.argv[2], sys.argv[3], sys.argv[4]))
    elif sys.argv[1] == 'index':
        make_index()
