"""Makes checkpoints.html from CHECKPOINTS.md, so that the page and the text cannot differ."""
import re,html,os
D=os.path.dirname(os.path.abspath(__file__)); T=open(D+'/CHECKPOINTS.md').read()
def inl(s):
    s=html.escape(s,quote=False); s=re.sub(r'\[([^\]]+)\]\((http[^)]+)\)',r'<a href="\2">\1</a>',s); s=re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',s)
    s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s); return re.sub(r'\*(.+?)\*',r'<i>\1</i>',s)
rows=re.findall(r'^\| (\d+) \| ([^|]+?) \| ?([^|]*?) ?\| ([^|]+?) \|$',T,re.M); assert len(rows)==10,len(rows)
money=[max(float(x) for x in re.findall(r'\$([\d.]+)',c)) for _,_,_,c in rows]
sec={int(n):b for n,b in re.findall(r'^## (\d+)\. .+?\n(.*?)(?=^## |^---)',T,re.M|re.S)}
GROUPS=eval(re.search(r'<!-- groups: (.+?) -->',T).group(1)); NEEDS=eval(re.search(r'<!-- owner: (.+?) -->',T).group(1))
out=[]
for title,note,nums in GROUPS:
    out.append(f'<section><h2>{title}<span>{note}</span></h2>')
    for n in nums:
        _,q,new,cost=rows[n-1]; body=sec[n]; fields=re.findall(r'^\| \*\*(.+?)\*\*(.*?) \| (.+) \|$',body,re.M); assert len(fields)>=8,(n,len(fields))
        extra=''.join(f'<p>{inl(p)}</p>' for p in re.sub(r'^\|.*$','',body,flags=re.M).split('\n') if p.strip())
        cls={'Go on':'go','Change':'ch','Stop':'st'}
        dl=''.join(f'<div class="{cls.get(k,"")}"><dt>{k}</dt><dd>{inl(v)}</dd></div>' for k,_,v in fields)
        tag=(f'<em class="pat">{NEEDS[n]}</em>' if n in NEEDS else '')+('<em>new check</em>' if new.startswith('Yes') else '')
        out.append(f'<details id="c{n}"><summary><b class="n">{n}</b><span class="q">{inl(q)}{tag}</span><span class="m"><i style="width:{max(1.2,100*money[n-1]/max(money)) if money[n-1] else 0:.1f}%"></i></span><span class="c">{cost}</span></summary><div class="body">{extra}<dl>{dl}</dl></div></details>')
    out.append('</section>')
top=re.search(r'<!-- page top -->\n(.*?)<!-- end -->',T,re.S).group(1).strip().split('\n\n')
part=lambda h: re.search(r'^## '+re.escape(h)+r'\n(.*?)(?=^## |^---|\Z)',T,re.M|re.S).group(1).strip()
tail='## What we need from you\n\n'+part('What we need from the owner').replace('for the owner to decide','for you to decide')+'\n\n## How a checkpoint stays fixed\n\n'+part('How a checkpoint stays fixed')
def block(t):
    r=[]
    for p in t.split('\n\n'):
        if p.startswith('## '): r.append(f'<h2>{inl(p[3:])}</h2>')
        elif re.match(r'(- |\d+\. )',p): tg='ol' if p[0].isdigit() else 'ul'; r.append(f'<{tg}>'+''.join(f'<li>{inl(re.sub(r"^(- |[0-9]+[.] )","",l))}</li>' for l in p.split('\n'))+f'</{tg}>')
        elif p.startswith('|'):
            l=[[c.strip() for c in x.strip('|').split('|')] for x in p.split('\n')]; r.append('<table class="stack"><thead><tr>'+''.join(f'<th>{inl(c)}</th>' for c in l[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td data-l="{html.escape(l[0][i])}">{inl(c)}</td>' for i,c in enumerate(x))+'</tr>' for x in l[2:])+'</tbody></table>')
        elif p.strip() and p.strip()!='---' and not p.startswith('<!--'): r.append(f'<p>{inl(p)}</p>')
    return ''.join(r)
CSS=''':root{color-scheme:light dark;--bg:light-dark(#ffffff,#0b1020);--ink:light-dark(#0e1530,#eef1fb);--soft:light-dark(#5a6382,#a9b2cf);--line:light-dark(#d9ddea,#28304d);--navy:#0b1f4d;--bar:light-dark(#2f55d4,#7d9bff);--field:light-dark(#eef2ff,#131a33);--go:light-dark(#0f7a4b,#62d39d);--ch:light-dark(#8f5a00,#f2bd55);--st:light-dark(#b3261e,#ff8d85)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 "Red Hat Text",system-ui,sans-serif;overflow-x:clip}
header{background:var(--navy);color:#fff;padding:clamp(24px,4vw,48px) max(5vw,16px)}header>div,main{max-width:1000px;margin:0 auto}.w{padding:8px max(5vw,16px) 56px}
h1{font:800 clamp(30px,5vw,46px)/1.06 "Red Hat Display",system-ui,sans-serif;margin:0 0 14px;text-wrap:balance}header p{margin:0 0 8px;max-width:66ch;color:#dfe6ff}header b{color:#fff}
h2{font:800 21px/1.2 "Red Hat Display",system-ui,sans-serif;margin:34px 0 6px;display:flex;gap:4px 12px;flex-wrap:wrap;align-items:baseline}h2 span{font:400 15px/1.3 "Red Hat Text",system-ui,sans-serif;color:var(--soft)}
details{border-top:1px solid var(--line)}section details:last-child{border-bottom:1px solid var(--line)}summary{display:grid;grid-template-columns:30px minmax(0,1fr) minmax(0,24%) 84px;gap:12px;align-items:center;min-height:56px;padding:8px 0;cursor:pointer;list-style:none}summary::-webkit-details-marker{display:none}summary:hover .q{text-decoration:underline;text-underline-offset:3px}summary:focus-visible{outline:3px solid var(--bar);outline-offset:2px}
.n{font:800 24px/1 "Red Hat Display",system-ui,sans-serif}.q{font-weight:600;display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center}.q em{font:500 13px/1 "Red Hat Text",system-ui,sans-serif;color:var(--soft)}.q em.pat{background:#ffd84d;color:#0e1530;padding:4px 8px;border-radius:99px}
.m i{display:block;height:14px;background:var(--bar);border-radius:0 4px 4px 0}.c{text-align:right;font-variant-numeric:tabular-nums}
.body{background:var(--field);padding:6px 18px 14px;margin:0 0 14px}dl{margin:0}dl div{display:grid;grid-template-columns:150px minmax(0,1fr);gap:12px;padding:8px 0;border-top:1px solid var(--line)}dl div:first-child{border:0}dt{font-weight:700}dd{margin:0;max-width:68ch}.go dt{color:var(--go)}.ch dt{color:var(--ch)}.st dt{color:var(--st)}
main>p,li{max-width:70ch}li{margin:4px 0}a{color:var(--bar)}table{width:100%;border-collapse:collapse}th,td{text-align:left;vertical-align:top;padding:9px 12px 9px 0;border-top:1px solid var(--line)}th{font-size:14px;color:var(--soft);border:0}
.bt{font:600 15px/1 "Red Hat Text",system-ui,sans-serif;min-height:44px;padding:0 16px;margin-top:22px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);cursor:pointer}
@media(max-width:600px){summary{grid-template-columns:26px minmax(0,1fr) auto}.m{grid-column:2/4;grid-row:2}.m i{height:8px}.body{padding:4px 12px 10px}dl div{grid-template-columns:1fr;gap:2px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px;border-top:1px solid var(--line)}.stack td{border:0;padding:2px 0}.stack td:first-child{font-weight:700}.stack td:empty{display:none}}'''
page=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Knowledge graph checkpoints</title>
<meta name="claude:search" content="Proposed research checkpoints for a test of five knowledge graph frameworks against plain search. A list of ten questions in order, each with its expected cost as a bar; open one to see the prediction, test, pass rule and what leads to go on, change or stop. Also called stage gates or go / no-go criteria.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Red+Hat+Display:wght@800&family=Red+Hat+Text:ital,wght@0,400;0,500;0,600;0,700;1,400&display=swap"><style>{CSS}</style></head><body>
<header><div><h1>{inl(top[0])}</h1>{''.join(f"<p>{inl(p)}</p>" for p in top[1:])}</div></header><div class="w"><main>
<button class="bt" id="all" type="button">Open all ten</button>{''.join(out)}{block(tail)}</main></div>
<script>{{const b=document.getElementById('all'),d=[...document.querySelectorAll('details')];b.onclick=()=>{{const o=d.some(x=>!x.open);d.forEach(x=>x.open=o);b.textContent=o?'Close all ten':'Open all ten'}}}}</script></body></html>'''
open(D+'/checkpoints.html','w').write(page); print('written',len(page))
