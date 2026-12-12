"""뉴스공장 노트 생성기. 저장소 루트에서:  python3 -I tools/mknote.py spec.json
spec.json 형식:
{"date":"2026-12-08","weekday":"TUE","title":"목록·H1 제목","footer_note":"(선택) 상단 안내문에 덧붙일 말",
 "corners":[{"name":"퍼니포","tag":"정치·사법","cls":"pol","headline":"소제목","cast":"출연: ...",
   "bullets":[["라벨","내용"],...],"sources":[["방송 인터뷰 전문","https://..."]],"note":["방송 밖 확인 (언론 보도)","내용"] 또는 생략}]}
cls: tech | mkt | pol | world
"""
import html
import json
import pathlib
import sys
import urllib.parse

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from rvlib import NAV, make_index, meta, page  # noqa: E402

e = html.escape


def link(text, url):
    u = urllib.parse.quote(url, safe=":/?=&%#~")
    return f'<a href="{e(u)}" target="_blank" rel="noopener">{e(text)}</a>'


def build(spec):
    date = spec["date"]
    corners = []
    for c in spec["corners"]:
        lis = "\n".join(f"<li><b>{e(l)}:</b> {e(t)}</li>" for l, t in c["bullets"])
        blk = ""
        if c.get("note"):
            blk = f'\n<div class="blk"><b>{e(c["note"][0])}</b><p>{e(c["note"][1])}</p></div>'
        src = "".join(link(t, u) for t, u in c.get("sources", []))
        corners.append(
            f'<h2 class="sec">{e(c["name"])}</h2>\n<article class="card"><div class="inner">\n'
            f'<span class="tag {c["cls"]}">{e(c["tag"])}</span>\n<h3>{e(c["headline"])}</h3>\n<p>{e(c["cast"])}</p>\n'
            f'<ul class="sum">\n{lis}\n</ul>{blk}\n<div class="src">{src}</div>\n</div></article>'
        )
    d = date.replace("-", ".")
    head = f'<header><div class="date">{d} {spec["weekday"]} · 뉴스공장 노트</div><h1>{e(spec["title"])}</h1></header>'
    notice = (
        '<p class="notice">유튜브 시사방송 「김어준의 겸손은힘들다 뉴스공장」 '
        f'{int(date[5:7])}월 {int(date[8:10])}일 방송의 코너별 요약입니다. 아래 내용은 <b>진행자와 출연자의 주장</b>이며 '
        '따로 표시하지 않은 것은 사실로 검증하지 않았습니다. AI(Claude)가 방송사 공개 전문을 바탕으로 새로 썼으며, '
        '받아쓰기 원문에 오류가 있을 수 있습니다.'
        + (" " + e(spec["footer_note"]) if spec.get("footer_note") else "")
        + "</p>"
    )
    body = NAV + head + "\n" + notice + "\n" + "\n".join(corners)
    out = pathlib.Path("notes") / f"{date}.html"
    out.write_text(page(f'뉴스공장 노트 · {d}', "../", body, meta("note", date, spec["title"])))
    return out


if __name__ == "__main__":
    print(build(json.loads(pathlib.Path(sys.argv[1]).read_text())))
    make_index()
