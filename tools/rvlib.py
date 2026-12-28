"""뉴스RV 공용 도구: 페이지 틀, 카드 변환, 목록 갱신. 저장소 루트에서 실행.

사용법
  python3 -I tools/rvlib.py card  <캔버스.dc.html> <YYYY-MM-DD> "<제목>" ["<첫 화면용 짧은 요약>"]
  python3 -I tools/rvlib.py index          # weekly/, cards/, notes/ 를 읽어 뉴스RV 첫 화면(news.html)과 대문(index.html)을 다시 만들고, 모든 글의 상단·공유 정보·이전/다음 링크를 맞춘다(여러 번 실행해도 안전)
노트는 notes/YYYY-MM-DD.html 을 직접 쓰되, page()와 meta('note', ...)를 쓰면 목록에 자동 반영된다.
"""
import datetime
import html
import pathlib
import re
import sys

FONT = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+KR:wght@400;500;600;700&amp;family=Black+Han+Sans&amp;display=swap">'
TOOLS = pathlib.Path(__file__).resolve().parent
URL = "https://pinkmanlab.com/"
TAGLINE = "뉴스를 싣고 달리는 작은 이동식 편집국"
KIND = {"weekly": "이번 주 뉴스RV", "cards": "뉴스 카드", "notes": "노트"}
SHORT = {"weekly": "주간", "cards": "카드", "notes": "노트"}
SITE = "제시핑크맨의 뉴스RV"
NAV = '<nav class="top"><a href="../news.html">← ' + SITE + '</a></nav>\n'
AI_CARD = '<p class="notice">AI(Claude)가 공개 기사를 바탕으로 정리한 글입니다. 오류가 있을 수 있으니 중요한 내용은 출처 원문을 확인해 주세요. 투자 권유가 아닙니다.</p>'


def meta(kind, date, title, summary=""):
    t = html.escape(title, quote=True)
    extra = f'<meta name="rv-sum" content="{html.escape(summary, quote=True)}">' if summary else ""
    return extra + f'<meta name="rv-kind" content="{kind}"><meta name="rv-date" content="{date}"><meta name="rv-title" content="{t}">\n'


def page(title, root, body, meta_tags="", suffix=True):
    full = f"{title} | {SITE}" if suffix else title
    return (
        '<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
        f"{meta_tags}<title>{full}</title>\n{FONT}\n"
        f'<link rel="stylesheet" href="{root}assets/style.css">\n</head>\n<body>\n<div class="wrap">\n{body}\n</div>\n</body>\n</html>\n'
    )


def make_card(src_path, date, title, summary=""):
    """아침 브리핑 캔버스(.dc.html) -> cards/DATE.html"""
    src = pathlib.Path(src_path).read_text()
    start = src.index('<div class="wrap">') + len('<div class="wrap">')
    body = src[start:src.index('</x-dc>')]
    body = body[:body.rindex('</footer>') + len('</footer>')].replace('viewbox=', 'viewBox=')
    out = pathlib.Path('cards') / f'{date}.html'
    out.write_text(page(f'뉴스 카드 · {date.replace("-", ".")}', '../', NAV + body + "\n" + AI_CARD, meta('card', date, title, summary)))
    return out


def _plain(fragment):
    return html.unescape(re.sub(r'<[^>]+>', '', fragment)).strip()


def _find(pattern, text):
    m = re.search(pattern, text, re.S)
    return m.group(1) if m else ""


def _cut(text, n):
    return text if len(text) <= n else text[:n - 1].rstrip(' ,·') + '…'


def _items(kind):
    """kind 폴더의 글을 최신순으로."""
    rows = []
    for p in pathlib.Path(kind).glob('*.html'):
        t = p.read_text()
        date, title = _find(r'name="rv-date" content="([^"]+)"', t), html.unescape(_find(r'name="rv-title" content="([^"]*)"', t))
        if not (date and title):
            continue
        heads = [_plain(h) for h in re.findall(r'<h3>(.*?)</h3>', t, re.S)]
        summary = html.unescape(_find(r'name="rv-sum" content="([^"]*)"', t))
        if not summary:
            summary = _plain(_find(r'class="oneline">.*?<p>(.*?)</p>', t)) if kind == 'cards' else ' / '.join(heads)
        rows.append({'kind': kind, 'date': date, 'title': title, 'href': f'{kind}/{p.name}', 'path': p,
                     'text': t, 'heads': heads, 'sum': summary})
    return sorted(rows, key=lambda r: r['date'], reverse=True)


def _short(date):
    d = datetime.date.fromisoformat(date)
    return f"{d.month}.{d.day} {'월화수목금토일'[d.weekday()]}"


def _og(title, desc, path, kind):
    t, d = html.escape(title, quote=True), html.escape(_cut(desc, 120), quote=True)
    return (f'<!--rv:og--><meta name="description" content="{d}"><meta property="og:site_name" content="{SITE}">'
            f'<meta property="og:type" content="{kind}"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}">'
            f'<meta property="og:url" content="{URL}{path}"><meta property="og:image" content="{URL}assets/og.png">'
            '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            '<meta name="twitter:card" content="summary_large_image"><!--/rv:og-->\n')


def _sync(rows):
    """이미 만들어진 글 페이지의 상단, 제목, 공유 정보, 이전/다음 링크를 현재 디자인에 맞춘다. 본문은 건드리지 않는다."""
    icon = (TOOLS / 'rv.svg').read_text().strip()
    for i, r in enumerate(rows):
        t, title = r['text'], html.escape(r['title'])
        t = re.sub(r'<!--rv:(og|pn)-->.*?<!--/rv:\1-->\n?', '', t, flags=re.S)
        t = re.sub(r'<title>.*?</title>', lambda _: f'<title>{title} | {SITE}</title>', t, count=1, flags=re.S)
        t = re.sub(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com[^>]*>', lambda _: FONT, t, count=1)
        t = re.sub(r'<nav class="top">.*?</nav>', lambda _: f'<nav class="top"><a href="../news.html">{icon}{SITE}</a><span>{KIND[r["kind"]]}</span></nav>', t, count=1, flags=re.S)
        t = t.replace('<h1>뉴스 카드 레터</h1>', f'<h1>{title}</h1>', 1)
        t = t.replace('</head>', _og(r['title'], r['sum'], r['href'], 'article') + '</head>', 1)
        links = ''
        for label, j in (('이전 글', i + 1), ('다음 글', i - 1)):
            if 0 <= j < len(rows):
                o = rows[j]
                links += f'<a href="../{o["href"]}"><small>{label}, {_short(o["date"])}</small><b>{html.escape(o["title"])}</b></a>'
        if links:
            head, tail = t.rsplit('</div>\n</body>', 1)
            t = f'{head}<!--rv:pn--><nav class="pn" aria-label="이전 글과 다음 글">{links}</nav><!--/rv:pn-->\n</div>\n</body>{tail}'
        if t != r['text']:
            r['path'].write_text(t)


def _lead(c):
    flow = _find(r'(<ol class="flow">.*?</ol>)', c['text'])  # 주간 글이면 한 주의 흐름도 보여 준다
    return (f'<a class="lead" href="{c["href"]}"><small>{KIND[c["kind"]]}, {_short(c["date"])}</small><h2>{html.escape(c["title"])}</h2>'
            f'<p>{html.escape(_cut(c["sum"], 110))}</p>{flow}<span class="go">{KIND[c["kind"]]} 읽기</span></a>')


def _ticker(c):
    rows = ''
    for name, val, cls, chg in re.findall(r'<tr><td>([^<]*)</td><td class="n">([^<]*)</td><td class="n ?(\w*)">([^<]*)</td>', c['text']):
        name = re.sub(r'\s*\(.*', '', name)
        if name in ('코스피', '원·달러', '다우', '나스닥'):
            rows += f'<li><span>{name}</span><b>{val}</b><em class="{cls}">{chg}</em></li>'
    head = _find(r'class="ticker".*?<h2>(.*?)</h2>', c['text'])
    return f'<section class="tkb"><div class="w"><ul class="tk">{rows}</ul><h2>{head}</h2></div></section>' if rows else ''


def make_index():
    weekly, cards, notes = _items('weekly'), _items('cards'), _items('notes')
    # 맨 위 큰 글: 주간 글과 뉴스 카드 중 가장 최근 것(같은 날이면 주간 글). 주간 글이 밀려나면 옆 칸에 남긴다.
    top = sorted(weekly + cards, key=lambda r: (r['date'], r['kind'] == 'weekly'), reverse=True)[:1]
    side = [r for r in weekly[:1] if r not in top]
    _sync(weekly)
    _sync(cards)
    _sync(notes)
    note = ''.join(f'<a class="nt weekly" href="{w["href"]}"><small>이번 주 뉴스RV, {_short(w["date"])}</small><h2>{html.escape(w["title"])}</h2></a>' for w in side)
    if notes:
        n = notes[0]
        note += (f'<a class="nt" href="{n["href"]}"><small>노트, {_short(n["date"])}</small><h2>{html.escape(n["title"])}</h2><ul>'
                + ''.join(f'<li>{html.escape(h)}</li>' for h in n['heads'][:4]) + '</ul></a>')
    old = sorted([r for r in weekly + cards + notes[1:] if r not in top + side], key=lambda r: (r['date'], r['kind'] != 'notes'), reverse=True)
    rows = '\n'.join(
        f'<li data-k="{r["kind"]}"><a href="{r["href"]}"><time datetime="{r["date"]}">{_short(r["date"])}</time>'
        f'<span class="k {r["kind"]}">{SHORT[r["kind"]]}</span><strong>{html.escape(r["title"])}</strong></a></li>' for r in old)
    hero = (f'<header class="hero">{(TOOLS / "hero.svg").read_text().strip()}<div class="w"><a class="lab" href="/">← Pinkman Lab</a><h1>{SITE}</h1><p>{TAGLINE}</p></div></header>\n'
            + (_ticker(top[0]) if top else ''))
    body = f'''<main>
<div class="front">{_lead(top[0]) if top else ""}
<aside>{note}</aside></div>
<section class="list"><div class="lh"><h2>지난 글</h2><div class="tabs" role="group" aria-label="글 종류" hidden><button type="button" data-f="" aria-pressed="true">전체</button><button type="button" data-f="weekly" aria-pressed="false">주간</button><button type="button" data-f="notes" aria-pressed="false">노트</button><button type="button" data-f="cards" aria-pressed="false">카드</button></div></div>
<ul id="rows">
{rows}
</ul><button type="button" id="more" hidden>더 보기</button></section>
</main>
<p class="notice">이 블로그의 글은 AI(Claude)의 도움으로 작성합니다. 방송 노트의 주장은 해당 출연자의 것입니다.</p>
<script src="assets/home.js"></script>'''
    out = page(SITE, '', body, _og(SITE, TAGLINE, 'news.html', 'website'), suffix=False)
    pathlib.Path('news.html').write_text(out.replace('<body>\n', f'<body class="home">\n{hero}\n', 1))

    make_home(sorted(weekly + cards + notes, key=lambda r: (r['date'], r['kind'] != 'notes'), reverse=True))


# 대문의 방 주소. 둘 다 이 저장소의 폴더다.
VOICE = "/voice/"
ARCHIVE = "/archive/"
LAB, LAB_TAG = "Pinkman Lab", "뉴스를 읽고, 불편을 모으고, 회전문을 기록하는 실험실"
FLASK = '<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12.5 5h7M14 5v8.500L7.600 24.500Q6.500 27 9.200 27h13.600q2.700 0 1.600-2.500L18 13.500V5M10.800 20h10.400"/></svg>'


def make_home(rows):
    """대문(index.html): tools/home_tpl.html 틀에 최근 글을 채운다. 종류마다 최신 5개까지."""
    seen, picked = {}, []
    for r in rows:
        seen[r['kind']] = seen.get(r['kind'], 0) + 1
        if seen[r['kind']] <= 5:
            picked.append(r)
    li = '\n'.join(
        f'<li data-k="{r["kind"]}"><a href="{r["href"]}"><time datetime="{r["date"]}">{_short(r["date"])}</time>'
        f'<span class="k">{SHORT[r["kind"]]}</span><strong>{html.escape(r["title"])}</strong></a></li>' for r in picked)
    og = re.sub(r'<meta property="og:image.*?630">', '', _og(LAB, LAB_TAG, '', 'website')).replace(f'site_name" content="{SITE}"', f'site_name" content="{LAB}"').replace('summary_large_image', 'summary')
    t = (TOOLS / 'home_tpl.html').read_text()
    for k, v in {'OG': og, 'FLASK': FLASK, 'VOICE': VOICE, 'ARCHIVE': ARCHIVE, 'COUNT': str(len(rows)), 'ROWS': li}.items():
        t = t.replace(f'@@{k}@@', v)
    pathlib.Path('index.html').write_text(t)
    make_sitemap(rows)


def make_sitemap(rows):
    """검색엔진용 안내 지도(sitemap.xml). 글이 늘면 자동으로 함께 늘어난다."""
    newest = rows[0]['date'] if rows else ''
    pages = [('', newest), ('news.html', newest), ('voice/', ''), ('archive/', ''), ('archive/door/', '')] + [(r['href'], r['date']) for r in rows]
    body = '\n'.join(f'  <url><loc>{URL}{path}</loc>' + (f'<lastmod>{d}</lastmod>' if d else '') + '</url>' for path, d in pages)
    pathlib.Path('sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + '\n</urlset>\n')


if __name__ == '__main__':
    if sys.argv[1] == 'card':
        print(make_card(*sys.argv[2:6]))
    elif sys.argv[1] == 'index':
        make_index()
