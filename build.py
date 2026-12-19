#!/usr/bin/env python3
"""아침 AI 브리핑 페이지 생성기.

data/YYYY-MM-DD.json 을 읽어
  YYYY-MM-DD/index.html  (그날 전문)
  index.html             (지난 브리핑 목록)
을 만든다. 사용법: python3 build.py
"""
import json, html, pathlib, datetime

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "data"
OUT = ROOT
SITE = "https://briefing.perceptrix.kr"
MAIN = "https://perceptrix.kr"
WEEK = "월화수목금토일"

CSS = """
:root{--bg:#F6F9FD;--ink:#1E2A4A;--sub:#55627F;--line:#DCE4F0;--card:#fff;--blue:#2B5C93;--tint:#EAF2FB;--coral:#FF9E7A;--coralbg:#FFF1EA}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font-family:Pretendard,-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;font-size:17px;line-height:1.7;word-break:keep-all}
a{color:var(--blue)}
.wrap{max-width:680px;margin:0 auto;padding:0 20px}
.top{display:flex;justify-content:space-between;align-items:center;padding:18px 0;font-size:14px}
.top a{color:var(--sub);text-decoration:none}
.top .brand{color:var(--ink);font-weight:700;letter-spacing:-.01em}
.mast{padding:28px 0 26px;border-bottom:2px solid var(--ink)}
.mast .kicker{font-size:15px;color:var(--sub);margin:0 0 6px}
.mast h1{font-size:40px;line-height:1.2;margin:0;letter-spacing:-.03em;font-weight:800}
.mast .count{margin:12px 0 0;color:var(--sub);font-size:15px}
.toc{list-style:none;margin:22px 0 0;padding:0;display:grid;gap:6px}
.toc a{display:flex;gap:10px;text-decoration:none;color:var(--ink);font-size:16px;line-height:1.5}
.toc a:hover span:last-child{text-decoration:underline}
.toc .n{color:var(--blue);font-weight:700;min-width:1.3em;flex:none}
.toc a span:last-child{min-width:0;overflow-wrap:anywhere}
h2{font-size:15px;color:var(--sub);font-weight:700;margin:44px 0 6px;padding-bottom:8px;border-bottom:1px solid var(--line)}
.item{padding:22px 0 24px;border-bottom:1px solid var(--line);scroll-margin-top:16px}
.item h3{display:flex;gap:10px;font-size:21px;line-height:1.45;margin:0 0 10px;letter-spacing:-.02em}
.item h3 .n{color:var(--blue);flex:none}
.item ul{margin:0;padding-left:1.15em}
.item li{margin:3px 0}
.so{margin:14px 0 0;padding:12px 14px;background:var(--tint);border-radius:10px;font-weight:600}
.src{margin:10px 0 0;font-size:14px;color:var(--sub)}
.tips{margin:40px 0 0;padding:24px 22px;background:var(--coralbg);border-radius:16px}
.tips h2{margin:0 0 4px;border:0;padding:0;color:var(--ink);font-size:20px}
.tips .note{margin:0 0 14px;font-size:14px;color:var(--sub)}
.tip{padding:14px 0;border-top:1px solid #F6D6C6}
.tip b{display:block;font-size:17px;margin-bottom:2px}
.tip p{margin:0}
.sub{margin:40px 0 0;padding:24px 22px;border:2px solid var(--ink);border-radius:16px}
.sub h2{margin:0 0 6px;border:0;padding:0;color:var(--ink);font-size:20px}
.sub p{margin:0 0 14px}
.btn{display:inline-block;background:var(--ink);color:#fff;text-decoration:none;font-weight:700;padding:12px 18px;border-radius:10px}
.btn:focus-visible,.toc a:focus-visible,.top a:focus-visible{outline:3px solid var(--coral);outline-offset:2px}
.form{display:grid;gap:14px;margin:24px 0 0}
.form label{display:grid;gap:6px;font-weight:600;font-size:15px}
.form input[type=text],.form input[type=tel]{font:inherit;font-weight:400;padding:12px 14px;border:1.5px solid var(--line);border-radius:10px;background:#fff;color:var(--ink)}
.form input:focus-visible{outline:3px solid var(--coral);outline-offset:1px}
.form .agree{display:flex;gap:8px;align-items:flex-start;font-weight:400;font-size:14px;color:var(--sub)}
.form button{font:inherit;font-weight:700;border:0;cursor:pointer}
.hp{position:absolute;left:-9999px}
.msg{margin:6px 0 0;font-weight:600}
.nav{display:flex;justify-content:space-between;gap:12px;margin:32px 0 0;font-size:15px}
footer{margin:48px 0 0;padding:20px 0 40px;border-top:1px solid var(--line);font-size:14px;color:var(--sub)}
.list{list-style:none;margin:20px 0 0;padding:0}
.list li{border-bottom:1px solid var(--line)}
.list a{display:block;padding:18px 0;text-decoration:none;color:var(--ink)}
.list .d{font-weight:800;font-size:19px}
.list .h{display:block;color:var(--sub);font-size:15px;margin-top:2px}
@media (max-width:480px){body{font-size:16px}.mast h1{font-size:32px}.item h3{font-size:19px}}
"""

def esc(s):
    return html.escape(s, quote=True)

def label_of(d):
    dt = datetime.date.fromisoformat(d)
    return f"{dt.month}월 {dt.day}일({WEEK[dt.weekday()]})"

def head(title, desc, url):
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#F6F9FD">
<meta property="og:type" content="article">
<meta property="og:site_name" content="퍼셉트릭스 Perceptrix">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{MAIN}/assets/og-image.png">
<meta property="og:locale" content="ko_KR">
<link rel="icon" href="https://perceptrix.kr/assets/favicon-64.png?v=2" type="image/png" sizes="64x64">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/static/pretendard-dynamic-subset.css">
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
<header class="top"><a class="brand" href="https://perceptrix.kr/">퍼셉트릭스</a><a href="/">지난 브리핑</a></header>
"""

FOOT = """<footer>매일 아침 AI 브리핑 · 퍼셉트릭스 Perceptrix · <a href="https://perceptrix.kr/">perceptrix.kr</a><br>
뉴스는 공식 발표와 언론 보도를 바탕으로 요약했으며, 자세한 내용은 각 출처를 확인해 주세요.</footer>
</div>
</body>
</html>
"""

SUB = """<section class="sub" aria-labelledby="sub-h">
<h2 id="sub-h">매일 아침 받아보기</h2>
<p>평일 아침, 실리콘밸리와 국내 AI 소식 그리고 바로 써먹는 활용 팁을 카카오톡으로 보내 드립니다.</p>
<a class="btn" href="/subscribe/">구독 신청하기</a>
</section>
"""

def build_day(data, prev_d, next_d):
    d = data["date"]
    label = data.get("label") or label_of(d)
    items = [it for s in data["sections"] for it in s["items"]]
    title = f"아침 AI 브리핑 | {label}"
    desc = " · ".join(it["title"] for it in items[:3])
    url = f"{SITE}/{d}/"
    out = [head(title, desc, url)]
    out.append(f'<main>\n<section class="mast"><p class="kicker">☕ 아침 AI 브리핑</p><h1>{esc(label)}</h1>'
               f'<p class="count">오늘의 소식 {len(items)}건 · 활용 팁 {len(data.get("tips", []))}개</p>')
    out.append('<ol class="toc" aria-label="오늘의 목록">')
    for i, it in enumerate(items, 1):
        out.append(f'<li><a href="#i{i}"><span class="n">{esc(it["n"])}</span><span>{esc(it["title"])}</span></a></li>')
    out.append('</ol></section>')
    k = 0
    for s in data["sections"]:
        out.append(f'<h2>{esc(s.get("emoji",""))} {esc(s["title"])}</h2>')
        for it in s["items"]:
            k += 1
            out.append(f'<article class="item" id="i{k}"><h3><span class="n">{esc(it["n"])}</span><span>{esc(it["title"])}</span></h3><ul>')
            out += [f"<li>{esc(b)}</li>" for b in it["bullets"]]
            out.append("</ul>")
            if it.get("so"):
                out.append(f'<p class="so">👉 {esc(it["so"])}</p>')
            out.append(f'<p class="src">출처: {esc(it["src"])}</p></article>')
    if data.get("tips"):
        out.append('<section class="tips" aria-labelledby="tips-h"><h2 id="tips-h">🛠 오늘의 AI 활용 팁</h2>'
                   '<p class="note">스레드·X 이용자들이 공유한 방법을 쉽게 다시 정리했습니다.</p>')
        for t in data["tips"]:
            out.append(f'<div class="tip"><b>{esc(t["title"])}</b><p>{esc(t["body"])}</p></div>')
        out.append("</section>")
    out.append(SUB)
    nav = ['<nav class="nav" aria-label="다른 날 브리핑">']
    nav.append(f'<a href="/{prev_d}/">← {esc(label_of(prev_d))}</a>' if prev_d else "<span></span>")
    nav.append(f'<a href="/{next_d}/">{esc(label_of(next_d))} →</a>' if next_d else '<a href="/">전체 목록</a>')
    nav.append("</nav>")
    out += nav
    out.append("</main>")
    out.append(FOOT)
    p = OUT / d / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(out), encoding="utf-8")
    return p

def build_index(all_data):
    title = "아침 AI 브리핑 | 퍼셉트릭스"
    desc = "매일 아침 실리콘밸리·국내 AI 소식과 바로 써먹는 활용 팁"
    out = [head(title, desc, f"{SITE}/")]
    out.append('<main>\n<section class="mast"><p class="kicker">☕ 퍼셉트릭스</p><h1>아침 AI 브리핑</h1>'
               f'<p class="count">{esc(desc)}</p></section>')
    out.append('<ul class="list">')
    for data in all_data:
        d = data["date"]
        heads = [it["title"] for s in data["sections"] for it in s["items"]][:2]
        out.append(f'<li><a href="/{d}/"><span class="d">{esc(label_of(d))}</span>'
                   f'<span class="h">{esc(" · ".join(heads))}</span></a></li>')
    out.append("</ul>")
    out.append(SUB)
    out.append("</main>")
    out.append(FOOT)
    (OUT / "index.html").write_text("\n".join(out), encoding="utf-8")

def build_subscribe():
    title = "아침 AI 브리핑 구독 신청 | 퍼셉트릭스"
    desc = "평일 아침 AI 소식과 활용 팁을 카카오톡으로 받아 보세요."
    out = [head(title, desc, f"{SITE}/subscribe/")]
    out.append('''<main>
<section class="mast"><p class="kicker">☕ 아침 AI 브리핑</p><h1>구독 신청</h1>
<p class="count">평일 아침, 실리콘밸리와 국내 AI 소식 그리고 바로 써먹는 활용 팁을 카카오톡으로 보내 드립니다. 구독료는 없습니다.</p></section>
<form class="form" id="sub" action="https://perceptrix.kr/contact.php" method="post" novalidate>
<div class="hp" aria-hidden="true"><label>웹사이트<input name="website" tabindex="-1" autocomplete="off"></label></div>
<input type="hidden" name="t" id="t">
<input type="hidden" name="신청_내용" value="아침 AI 브리핑 구독">
<input type="hidden" name="유입" value="briefing">
<label for="s-name">이름<input type="text" id="s-name" name="담당자" required autocomplete="name"></label>
<label for="s-contact">카카오톡 받을 휴대폰 번호<input type="tel" id="s-contact" name="연락처" required autocomplete="tel" placeholder="010-0000-0000"></label>
<label for="s-org">소속 (선택)<input type="text" id="s-org" name="기관명" autocomplete="organization" placeholder="회사·기관명, 없으면 비워 두세요"></label>
<label class="agree" for="s-agree"><input type="checkbox" id="s-agree" name="동의" value="Y" required><span>브리핑 발송을 위한 개인정보(이름, 휴대폰 번호, 소속) 수집·이용에 동의합니다. 구독을 그만두시면 바로 지웁니다. <a href="https://perceptrix.kr/privacy.html">개인정보처리방침</a></span></label>
<button class="btn" type="submit">구독 신청하기</button>
<p class="msg" id="sub-msg" role="status" aria-live="polite"></p>
</form>
<nav class="nav"><a href="/">← 지난 브리핑 보기</a><span></span></nav>
</main>
<script>
(function(){var f=document.getElementById('sub'),m=document.getElementById('sub-msg');document.getElementById('t').value=Date.now();
f.addEventListener('submit',function(e){e.preventDefault();
var n=f.elements['담당자'],c=f.elements['연락처'],a=f.elements['동의'],o=f.elements['기관명'];
if(!n.value.trim()||!c.value.trim()){m.textContent='이름과 휴대폰 번호를 적어 주세요.';return;}
if(!a.checked){m.textContent='개인정보 수집·이용에 동의해 주세요.';return;}
if(!o.value.trim())o.value='개인';
var b=f.querySelector('button');b.disabled=true;m.textContent='보내는 중입니다…';
fetch(f.action,{method:'POST',mode:'no-cors',body:new FormData(f)})
.then(function(){f.reset();m.textContent='신청이 접수됐습니다. 곧 카카오톡으로 안내해 드리겠습니다.';})
.catch(function(){m.textContent='접수하지 못했습니다. 잠시 뒤 다시 시도하거나 010-5361-7200으로 문자 주세요.';})
.finally(function(){b.disabled=false;});});})();
</script>''')
    out.append(FOOT)
    p = OUT / "subscribe" / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(out), encoding="utf-8")
    return p

def main():
    print("built", build_subscribe())
    files = sorted(SRC.glob("????-??-??.json"))
    all_data = [json.loads(f.read_text(encoding="utf-8")) for f in files]
    dates = [x["date"] for x in all_data]
    for i, data in enumerate(all_data):
        prev_d = dates[i - 1] if i > 0 else None
        next_d = dates[i + 1] if i + 1 < len(dates) else None
        print("built", build_day(data, prev_d, next_d))
    build_index(list(reversed(all_data)))
    print("built", OUT / "index.html")

if __name__ == "__main__":
    main()
