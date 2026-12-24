"""'이번 주 뉴스RV' 주간 글 생성기. 저장소 루트에서:  python3 -I tools/mkweekly.py spec.json
spec.json 형식:
{"date":"2026-12-26","weekday":"SAT","title":"제목","summary":"첫 화면용 요약(80자 안팎)",
 "figures":{"head":"한 주 지표 · 12/18(금) → 12/24(목)","rows":[["코스피","5,223.44","▲1.42%"],...]} 또는 생략,
 "flow":[["12.22 화","무슨 일"],...],                      한 주의 흐름 3~5칸
 "sections":[{"head":"소제목","paras":["문단",...]},...],
 "watch":["앞으로 볼 것",...],
 "comment":["사용자가 직접 말한 의견 문단",...],            아직 없으면 [] (칸이 아예 보이지 않는다)
 "sources":[["매체(내용)","https://..."],...]}
"""
import html
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from mknote import link  # noqa: E402
from rvlib import NAV, make_index, meta, page  # noqa: E402

e = html.escape
NOTICE = ('<p class="notice">AI(Claude)가 공개 기사를 바탕으로 정리한 글입니다. \'제시핑크맨의 생각\'은 블로그 주인의 의견입니다. '
          '오류가 있을 수 있으니 중요한 내용은 출처 원문을 확인해 주세요. 투자 권유가 아닙니다.</p>')


def build(s):
    d = s["date"].replace("-", ".")
    out = [f'<header><div class="date">{d} {s["weekday"]} · 이번 주 뉴스RV</div><h1>{e(s["title"])}</h1></header>',
           f'<section class="oneline"><div class="lb">한 주 요약</div><p>{e(s["summary"])}</p></section>']
    out.append('<ol class="flow">' + "".join(f"<li><b>{e(day)}</b><span>{e(txt)}</span></li>" for day, txt in s["flow"]) + "</ol>")
    for sec in s["sections"]:
        out.append(f'<section class="prose"><h2>{e(sec["head"])}</h2>' + "".join(f"<p>{e(p)}</p>" for p in sec["paras"]) + "</section>")
    if s.get("figures"):
        rows = "".join(f'<tr><td>{e(n)}</td><td class="n">{e(v)}</td><td class="n {"d" if c.startswith("▼") else "u" if c.startswith("▲") else ""}">{e(c)}</td></tr>'
                       for n, v, c in s["figures"]["rows"])
        out.append(f'<section class="ticker" aria-label="한 주 지표"><h2>{e(s["figures"]["head"])}</h2><table>{rows}</table></section>')
    if s.get("comment"):
        out.append('<section class="prose mine"><h2>제시핑크맨의 생각</h2>' + "".join(f"<p>{e(p)}</p>" for p in s["comment"]) + "</section>")
    out.append('<section class="prose"><h2>앞으로 볼 것</h2><ul>' + "".join(f"<li>{e(w)}</li>" for w in s["watch"]) + "</ul></section>")
    out.append('<section class="prose"><h2>출처</h2><div class="src">' + "".join(link(t, u) for t, u in s["sources"]) + "</div></section>")
    path = pathlib.Path("weekly") / f'{s["date"]}.html'
    path.parent.mkdir(exist_ok=True)
    path.write_text(page(s["title"], "../", NAV + "\n".join(out) + "\n" + NOTICE, meta("weekly", s["date"], s["title"], s["summary"])))
    return path


if __name__ == "__main__":
    spec = json.loads(pathlib.Path(sys.argv[1]).read_text())
    print(build(spec))
    make_index()
    if not spec.get("comment"):
        print("주의: '제시핑크맨의 생각'이 비어 있습니다. 사용자의 말을 받은 뒤 채워서 다시 실행하세요.")
