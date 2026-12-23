#!/usr/bin/env python3
"""Builds the website into docs/ (for GitHub Pages) and preview/ (one page, for a Claude artifact).
Run: python3 build.py      Needs only Python 3. Edit text in src/content_en.py and src/content_ga.py."""
import html,json,math,os,re,shutil,sys
R=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,R+'/src')
import content_en as en,content_ga as ga
from islands import ISLANDS,LABEL
# ---- Settings ----
DRAFT=True                      # False for launch: hides "New in this draft" labels and lets search engines in
SITE='https://oileain.net'      # the final address, no slash at the end
EMAIL='comhdhailoileainnaheireann@gmail.com'
FB='https://www.facebook.com/oileain/'
NPF='https://www.npf.ie/wp-content/uploads/0628-Comhdhail-Oileain-na-hEireann.compressed.pdf'
# ------------------
C={'en':en,'ga':ga};e=html.escape
META={'leaving-cert-2026':('2026',[0,1]),'housing-report':('2023',[2,3]),'housing-crisis':('2022',[2,3]),'housing-survey':('2022',[3,2]),'strategy-statement':('2021',[4,1,0]),'covid-roadmap':('2020',[5])}
MAIN=['home','about','work','islands','news','submissions','calendar','contact']
IDS=MAIN+['privacy']+list(META)+['island-'+i[0] for i in ISLANDS]
def path(l,p):
    s='' if p=='home' else 'news/'+p+'/' if p in META else 'islands/'+p[7:]+'/' if p.startswith('island-') else p+'/'
    return ('ga/' if l=='ga' else '')+s
def xy(la,lo):return round((lo+10.75)*math.cos(math.radians(53.4))*100,1),round((55.55-la)*100,1)
def nm(i,l):return i[1] if l=='ga' else i[2] or i[1]
def num(n):return '–' if n is None else f'{n:,}'
def mapsvg(l,only=None):
    u=C[l].UI;pts=[];seen=set()
    for i in ISLANDS:
        k=i[9] or i[0]
        if i[7] is None or k in seen or(only and (only[9] or only[0])!=k):continue
        seen.add(k);x,y=xy(i[7],i[8]);t=nm(only,l) if only else C[l].GROUPS[k] if i[9] else nm(i,l).replace(' (Donegal)','').replace(' (Galway)','')
        pts.append([k,x,y,y,t,LABEL.get(k,('l',0))[0],i])
    # Spread labels so none overlap, with a thin line back to the dot
    for side in 'lr':
        g=sorted((q for q in pts if q[5]==side),key=lambda q:q[2])
        for _ in range(60):
            for m,n in zip(g,g[1:]):
                if n[3]-m[3]<14.5:c=(m[3]+n[3])/2;m[3]=c-7.3;n[3]=c+7.3
    o=''
    for k,x,y,ly,t,side,i in pts:
        d=1 if side=='r' else -1;lx=x+d*(12 if only else 20)
        g=f'<path class="ln" d="M{x} {y}L{lx-d*3} {ly:.1f}"/><circle class="dot" cx="{x}" cy="{y}" r="{7 if only else 4.6}"/><text x="{lx}" y="{ly+4.4:.1f}" text-anchor="{"start" if d>0 else "end"}">{e(t)}</text>'
        o+=g if only or i[9] else f'<a href="@island-{i[0]}">{g}</a>'
    return f'<svg viewBox="-75 0 405 430" role="{"img" if only else "group"}" aria-label="{e(u["mapl"])}"><image href="%assets/map.svg" x="-70" y="0" width="400" height="430"/>{o}</svg>'
def top(t,s,back=''):return f'<div class="top"><div class="w">{back}<h1>{t}</h1><p>{s}</p></div></div>'
def body(l,p):
    c=C[l];u=c.UI
    if p=='home':
        ps=c.POSTS;L=ps['leaving-cert-2026'];hero=open(R+'/src/hero.svg').read()
        hero=re.sub(r'(id="|href="#)([acdh])"',lambda m:m[1]+l+m[2]+'"',hero)
        if l=='ga':hero=hero.replace('Illustration of sixteen islands at sunrise, with a lighthouse, cottages and a ferry','Léaráid de shé oileán déag le héirí na gréine, le teach solais, tithe agus bád farantóireachta')
        more=''.join(f'<article><p class="meta">{ps[k][1]} · {ps[k][2]}</p><h3><a href="@{k}">{ps[k][0]}</a></h3></article>' for k in('housing-report','housing-crisis','strategy-statement'))
        fr=re.search(r'<ul class="fronts">.*?</ul>',c.P['work'][3],re.S)[0];de=re.search(r'<h2>[^<]*</h2><div>(<p>.*?</p>)',c.P['work'][3],re.S)[1]
        tot=sum(i[4] or 0 for i in ISLANDS)
        tasks=''.join(f'<li><a href="@{k}"><b>{u[t]}</b><span>{u[t+"s"]}</span></a></li>' for k,t in(('news','t1'),('islands','t2'),('contact','t3'),('about','t4'),('calendar','t5'),('submissions','t6')))
        return u['h1'],u['hs'],f'''<section class="hero"><div class="w"><h1 lang="ga">{u['h1'].replace('na hÉ','na&nbsp;hÉ')}</h1><p class="sub" lang="{u['subl']}">{u['sub']}</p><p>{u['hs']}</p><div class="go"><a class="b" href="@news">{u['latest']}</a><a class="b o" href="@islands">{u['explore']}</a></div></div>{hero}</section>
<section class="band"><div class="w"><h2>{u['ask']}</h2><ul class="tasks">{tasks}</ul></div></section>
<section class="band sea"><div class="w"><h2 style="margin-bottom:28px">{u['latest']}</h2><div class="lead"><article><p class="meta">{L[1]} · {L[2]}</p><h3 class="bigh"><a href="@leaving-cert-2026">{L[0]}</a></h3><p>{L[3]}</p><a class="b" href="@leaving-cert-2026">{u['more']}</a></article><div class="more">{more}</div></div></div></section>
<section class="band"><div class="w two"><h2>{u['founded']}</h2><div><p>{u['aim']}</p><div class="nums"><div><b>16</b>{u['n1']}</div><div><b>{tot:,}</b>{u['n2']}</div><div><b>12</b>{u['n3']}</div><div><b>5</b>{u['n4']}</div></div><p class="meta">{u['nn']}</p><a href="@about">{u['hist']}</a></div></div></section>
<section class="band tint"><div class="w"><h2>{u['dec']}</h2><div style="margin-top:14px">{de}</div>{fr}<p class="go" style="margin-top:24px"><a class="b" href="@work">{u['see']}</a><a class="b o" href="{FB}">{u['follow']}</a></p></div></section>'''
    if p in c.P:t,d,s,h=c.P[p];return t,d,top(t,s)+h.replace('{FB}',FB)
    if p in META:
        t,dt,cat,s,h=c.POSTS[p];inshort=f'<div class="short"><h2>{u["short"]}</h2><p>{c.SHORT[p]}</p></div>' if p in c.SHORT else '';b=('submissions','backs') if p=='strategy-statement' else('news','back')
        return re.sub('<.*?>','',t),s,top(t,f'{dt} · {cat}')+f'<div class="w band"><article class="post">{inshort}{h}</article></div>'
    if p=='islands':
        h=''
        for k,n in c.COUNTY.items():
            rows=''.join(f'<tr><td><a href="@island-{i[0]}">{e(nm(i,l))}</a>'+(f'<small lang="{"en" if l=="ga" else "ga"}">{e(i[2] if l=="ga" else i[1])}</small>' if i[2] else '')+f'</td><td>{num(i[4])}</td><td>{num(i[5])}</td></tr>' for i in ISLANDS if i[3]==k)
            h+=f'<div class="cty"><h2 id="{l}-county-{k}" tabindex="-1">{n}</h2><table><thead><tr><th scope="col">{u["isle"]}</th><th scope="col">{u["p16"]}</th><th scope="col">{u["p22"]}</th></tr></thead><tbody>{rows}</tbody></table></div>'
        tot=sum(i[4] or 0 for i in ISLANDS)
        return u['islands'],u['isli'],top(u['islands'],u['isli'])+f'<section class="band" data-isl><div class="w"><div class="find"><label for="{l}-isl">{u["find"]}</label><input id="{l}-isl" type="search" autocomplete="off"><p class="none" role="status" hidden>{u["noisl"]}</p></div><p class="jump"><b>{u["jump"]}</b>{"".join(f'<a href="#{l}-county-{k}">{n}</a>' for k,n in c.COUNTY.items())}</p></div><div class="w isl"><div class="map">{mapsvg(l)}</div><div>{h}<dl><div><dt>{u["tot"]}</dt><dd>{tot:,}</dd></div></dl><p class="meta">{u["src"]}</p><div class="draft">{c.NEW}<p class="meta">{u["src2"]}</p></div></div></div></section>'
    if p.startswith('island-'):
        i=next(x for x in ISLANDS if x[0]==p[7:]);n=nm(i,l);f=c.FACTS.get(i[0],'')
        row=lambda a,b:f'<div><dt>{a}</dt><dd>{b}</dd></div>'
        dl=row(u['ename'],e(i[2])) if l=='ga' and i[2] else row(u['names'],f'<span lang="ga">{e(i[1])}</span>') if l=='en' else ''
        dl+=row(u['county'],c.COUNTY[i[3]])+row(u["p16"],num(i[4]) if i[4] is not None else u['nof'])+(row(u["p22"],num(i[5])) if i[5] is not None else '')+(row(u['gt'],u['yes']) if i[6] else '')
        near=''.join(f'<li><a href="@island-{x[0]}">{e(nm(x,l))}</a></li>' for x in ISLANDS if x[3]==i[3] and x is not i)
        near=f'<h2>{u["near"]}{c.COUNTY[i[3]]}</h2><ul class="pts">{near}</ul>' if near else ''
        m=f'<div class="map">{mapsvg(l,i)}</div>' if i[7] else ''
        return n,f'{n}, {u["county"]} {c.COUNTY[i[3]]}',top(e(n),f or f'{u["county"]} {c.COUNTY[i[3]]}')+f'<section class="band"><div class="w {"isl" if m else ""}">{m}<div class="post">{c.NEW}<dl>{dl}</dl><p class="meta">{u["src"]}</p>{near}</div></div></section>'
    if p=='news':
        chips=f'<button type="button" data-topic="" aria-pressed="true">{u["allt"]}</button>'+''.join(f'<button type="button" data-topic="{t}" aria-pressed="false">{t}</button>' for t in c.TOPICS)
        ys=sorted({v[0] for v in META.values()},reverse=True);rows=''
        for k,(y,ts) in META.items():
            t,dt,cat,s,h=c.POSTS[k];rows+=f'<article class="row" data-y="{y}" data-t="{"|".join(c.TOPICS[x] for x in ts)}" data-k="{e(re.sub(r"<.*?>"," ",h.replace(c.NEW,"")))}"><p class="meta">{dt} · {cat}</p><h3><a href="@{k}">{t}</a></h3><p>{s}</p></article>'
        return u['news'],u['newsi'],top(u['news'],u['newsi'])+f'<section class="band"><div class="w" data-news><div class="find"><label for="{l}-q">{u["search"]}</label><div class="sr"><input id="{l}-q" type="search"><button class="b" type="button" data-go>{u["go"]}</button></div><details><summary>{u["narrow"]}</summary><div class="chips" role="group" aria-label="{u["topics"]}">{chips}</div><label for="{l}-y">{u["year"]}</label><select id="{l}-y"><option value="">{u["ally"]}</option>{"".join(f"<option>{y}</option>" for y in ys)}</select></details></div><h2 style="margin:40px 0 20px">{u["latest"]}</h2><p class="meta" role="status" data-count="{u["count"]}"></p><div>{rows}<p class="none" hidden>{u["none"]}</p></div></div></section>'
    if p=='submissions':
        t,dt,cat,s,h=c.POSTS['strategy-statement']
        return u['submissions'],u['subi'],top(u['submissions'],u['subi'])+f'<section class="band"><div class="w"><article class="row"><p class="meta">{dt} · {cat}</p><h3><a href="@strategy-statement">{t}</a></h3><p>{s}</p></article><article class="row">{c.NEW}<h3><a href="{NPF}">{u["npf"]}</a></h3><p>{u["npfd"]} {u["pdf"]}</p></article></div></section>'
    if p=='calendar':
        ev=''.join(f'<article class="row" data-date="{d}"><p class="meta">{t}</p><h3>{n}</h3><p>{w}</p>'+(f'<p style="margin-top:10px"><a href="%events/{d}-{l}.ics">{u["ics"]}</a></p>' if d>=TODAY else '')+'</article>' for d,t,n,w in c.EVENTS)
        return u['calendar'],u['cali'],top(u['calendar'],u['cali'])+f'<section class="band"><div class="w" data-cal><h2>{u["up"]}</h2><div class="up" style="margin:14px 0 48px"><p class="empty">{u["noev"]} <a href="{FB}">Facebook</a></p></div><h2 style="margin-bottom:20px">{u["past"]}</h2>{c.NEW}<div class="past">{ev}</div></div></section>'
    if p=='contact':
        return u['contact'],u['coni'],top(u['contact'],u['coni'])+f'''<section class="band"><div class="w two"><div><h2 style="margin-bottom:12px">{u['email']}</h2><p class="big"><a href="mailto:{EMAIL}">{EMAIL}</a></p><p><button class="b o" type="button" data-copyad="{EMAIL}" data-ok="{e(u['copiedad'])}">{u['copyad']}</button></p><p class="ok" role="status"></p><h2 style="margin:36px 0 12px">Facebook</h2><p><a class="b" href="{FB}">{u['follow']}</a></p><h2 style="margin:36px 0 12px">{u['post']}</h2><p>Inishlyre, Westport, Co. Mayo</p></div>
<form novalidate data-to="{EMAIL}" data-subject="{e(u['subj'])}" data-opened="{e(u['opened'])}" data-copied="{e(u['copied'])}" data-fail="{e(u['fail'])}"><h2 style="margin-bottom:12px">{u['write']}</h2><ol class="pts">{u['steps']}</ol><p>{u['how']}</p>
<div class="fld"><label for="{l}-name">{u['fname']}</label><p class="err" id="{l}-name-e" hidden>{u['e1']}</p><input id="{l}-name" name="name" required autocomplete="name" aria-describedby="{l}-name-e"></div><div class="fld"><label for="{l}-message">{u['fmsg']}</label><p class="err" id="{l}-message-e" hidden>{u['e2']}</p><textarea id="{l}-message" name="message" required aria-describedby="{l}-message-e"></textarea></div><div class="go"><button class="b">{u['send']}</button><button class="b o" type="button" data-copy>{u['copy']}</button></div><output class="ok" style="display:block;margin-top:16px"></output><p class="meta" style="margin-top:12px">{u['nomail']}</p></form></div></section>'''
    if p=='privacy':return u['privacy'],u['priv'],top(u['privacy'],u['priv'])+f'<div class="w band"><article class="post">{c.PRIV.replace("{EMAIL}",EMAIL)}</article></div>'
def shell(l,p,inner):
    u=C[l].UI;o='en' if l=='ga' else 'ga';sec='news' if p in META else 'islands' if p.startswith('island-') else p
    if p=='strategy-statement':sec='submissions'
    lab=lambda k:u.get(k) or C[l].P[k][0]
    nav=''.join(f'<a href="@{k}"{" aria-current=page" if k==sec else ""}>{lab(k)}</a>' for k in MAIN);f=''.join(f'<li><a href="@{k}">{lab(k)}</a></li>' for k in MAIN+['privacy'])
    title=re.sub('<.*?>','',C[l].POSTS[p][0]) if p in META else nm(next(x for x in ISLANDS if x[0]==p[7:]),l) if p.startswith('island-') else lab(p)
    trail='' if p=='home' else f'<nav class="trail" aria-label="{u["here"].rstrip(":")}"><div class="w"><span>{u["here"]}</span> <a href="@home">{u["home"]}</a>'+(f' <i>›</i> <a href="@{sec}">{lab(sec)}</a>' if sec!=p else '')+f' <i>›</i> <span aria-current="page">{e(title,False)}</span></div></nav>'
    helpbox='<aside class="help tint"><div class="w">'+(f'<div><h2>{u["helph"]}</h2><p>{u["helpp"]}</p></div><a class="b" href="@contact">{u["helpb"]}</a>' if p!='contact' else '')+f'<button class="b o" type="button" data-top>{u["totop"]}</button></div></aside>'
    return f'''<a class="skip b" href="#{l}-{p}-main">{u['skip']}</a><div class="util" role="region" aria-label="{u['tools']}"><div class="w"><button type="button" data-size data-a="{u['bigger']}" data-b="{u['normal']}" aria-pressed="false">{u['bigger']}</button><a class="lang" href="~{p}" lang="{o}" hreflang="{o}">{u['other']}</a></div></div><header><div class="w"><a class="name" href="@home"><img src="%assets/logo.svg" alt="" width="61" height="90"><span lang="ga">{u['name'].replace('na hÉ','na&nbsp;hÉ')}<small lang="{u['subl']}">{u['sub']}</small></span></a><button class="menu" aria-expanded="false" aria-controls="nav-{l}-{p}" data-close="{u['close']}"><svg viewBox="0 0 20 16" width="20" height="16" aria-hidden="true"><path d="M0 2h20M0 8h20M0 14h20" stroke="currentColor" stroke-width="2.5"/></svg><span>{u['menu']}</span></button><nav class="main" id="nav-{l}-{p}" aria-label="{u['menu']}">{nav}</nav></div></header>{trail}<main id="{l}-{p}-main" tabindex="-1">{inner}</main>{helpbox}
<footer class="sea foot"><div class="w"><div><h2 lang="ga" style="font-size:26px">{u['name']}</h2><p lang="{u['subl']}" style="margin:8px 0 18px">{u['sub']}</p><p><a href="mailto:{EMAIL}" style="overflow-wrap:anywhere">{EMAIL}</a><br><a href="{FB}">{u['follow']}</a></p></div><ul>{f}</ul>{f"<small>{u['draft']}</small>" if DRAFT else ''}</div></footer>'''
def finish(h,l):
    h=re.sub(r'(<a [^>]*href="https?://[^"]*"[^>]*>)(.*?)</a>',lambda m:f'{m[1]}{m[2]} <span class="ext">{C[l].UI["ext"]}</span></a>',h)
    if DRAFT:return h
    h=re.sub(r'<span class="new">.*?</span>','',h)
    return re.sub(r'\s*<a href="http://oileain\.net/index\.php/[^"]*">.*?</a>\.','',h)
def write(p,s):os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'w',encoding='utf-8').write(s)
def ics(d,n,w):
    x=lambda s:s.replace('\\','\\\\').replace(',','\\,').replace(';','\\;');import datetime as D
    a=D.date.fromisoformat(d);z=a+D.timedelta(1)
    return '\r\n'.join(['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Irish Islands Federation//EN','BEGIN:VEVENT',f'UID:{d}@oileain.net',f'DTSTAMP:{a:%Y%m%d}T000000Z',f'DTSTART;VALUE=DATE:{a:%Y%m%d}',f'DTEND;VALUE=DATE:{z:%Y%m%d}','SUMMARY:'+x(n),'LOCATION:'+x(w),'END:VEVENT','END:VCALENDAR',''])
import datetime;TODAY=datetime.date.today().isoformat()
# The not-found page must work both at name.github.io/repository/ and at the final domain
BASE="""<script>document.write('<base href="'+(location.hostname.endsWith('.github.io')?'/'+location.pathname.split('/')[1]+'/':'/')+'">')</script>"""
def main():
    D=R+'/docs';V=R+'/preview'
    for o in(D,V):shutil.rmtree(o,ignore_errors=True);shutil.copytree(R+'/src/assets',o+'/assets');shutil.copytree(R+'/src/fonts',o+'/fonts')
    for f in os.listdir(R+'/src/root'):
        if f!='README.txt':shutil.copy(R+'/src/root/'+f,D)
    secs='';sm=''
    for l in C:
        for p in IDS:
            t,d,inner=body(l,p);h=finish(shell(l,p,inner),l);me=path(l,p);up='../'*me.count('/');o='en' if l=='ga' else 'ga'
            rel=lambda q,lg=l:(up+path(lg,q)) or './'
            s=re.sub(r'href="@([\w-]+)"',lambda m:f'href="{rel(m[1])}"',h);s=re.sub(r'href="~([\w-]+)"',lambda m:f'href="{rel(m[1],o)}"',s);s=re.sub(r'(href|src)="%',lambda m:f'{m[1]}="{up}',s)
            title=f"{C[l].UI['name']} | {C[l].UI['sub']}" if p=='home' else f"{t} | {C[l].UI['name']}"
            head=f'''<!DOCTYPE html>
<html lang="{'ga' if l=='ga' else 'en-IE'}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title,False)}</title><meta name="description" content="{e(d)}">{'<meta name="robots" content="noindex">' if DRAFT else ''}
<link rel="canonical" href="{SITE}/{me}"><link rel="alternate" hreflang="en" href="{SITE}/{path('en',p)}"><link rel="alternate" hreflang="ga" href="{SITE}/{path('ga',p)}"><link rel="alternate" hreflang="x-default" href="{SITE}/{path('en',p)}">
<meta property="og:type" content="{'article' if p in META else 'website'}"><meta property="og:title" content="{e(t)}"><meta property="og:description" content="{e(d)}"><meta property="og:url" content="{SITE}/{me}"><meta property="og:image" content="{SITE}/assets/share.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}assets/favicon-48.png" sizes="48x48" type="image/png"><link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="{up}assets/apple-touch-icon.png"><link rel="stylesheet" href="{up}assets/style.css"><script>document.documentElement.className='js'</script></head><body>
'''
            org=json.dumps({'@context':'https://schema.org','@type':'NGO','name':'Comhdháil Oileáin na hÉireann','alternateName':'Irish Islands Federation','url':SITE,'email':EMAIL,'foundingDate':'1984','sameAs':[FB]},ensure_ascii=False)
            write(f'{D}/{me}index.html',head+s+(f'<script type="application/ld+json">{org}</script>' if p=='home' else '')+f'<script src="{up}assets/site.js" defer></script></body></html>\n')
            sm+=f'<url><loc>{SITE}/{me}</loc></url>'
            v=lambda lg,q:q if lg=='en' else 'ga-'+q
            s=re.sub(r'href="@([\w-]+)"',lambda m:f'href="#{v(l,m[1])}"',h);s=re.sub(r'href="~([\w-]+)"',lambda m:f'href="#{v(o,m[1])}"',s);s=re.sub(r'(href|src)="%',r'\1="',s)
            secs+=f'<div data-v="{v(l,p)}" lang="{l}"{"" if (l,p)==("en","home") else " hidden"}>{s}</div>\n'
        for d,t,n,w in C[l].EVENTS:
            if d>=TODAY:
                for o_ in(D,V):write(f'{o_}/events/{d}-{l}.ics',ics(d,n,w))
    write(D+'/sitemap.xml',f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
    write(D+'/robots.txt',('User-agent: *\nDisallow: /\n' if DRAFT else f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n'));write(D+'/.nojekyll','')
    # Old WordPress addresses keep working
    for a,b in{'news':'news/','contact-us':'contact/','calendar':'calendar/','submissions-2':'submissions/','the-islands-2':'islands/','author/mayo':'news/','category/island-housing':'news/','category/island-schools':'news/','tag/island-schools':'news/','':''}.items():
        q=f'index.php/{a}/' if a else 'index.php/';r='../'*q.count('/')+b
        write(f'{D}/{q}index.html',f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Comhdháil Oileáin na hÉireann | Irish Islands Federation</title><link rel="canonical" href="{SITE}/{b}"><meta http-equiv="refresh" content="0;url={r}"><a href="{r}">Continue to the new page</a></html>\n')
    w=''.join(f'<div lang="{l}"><h1>{C[l].UI["nf"]}</h1><p>{C[l].UI["nfp"]}</p><p><a class="b" href="{path(l,"home") or "./"}">{C[l].UI["nfb"]}</a></p></div>' for l in C)
    write(D+'/404.html',f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found</title>{BASE}<link rel="icon" href="assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="assets/style.css"></head><body><main class="w band two">{w}</main></body></html>\n')
    router='''<script>(()=>{const V=[...document.querySelectorAll('[data-v]')],show=first=>{const h=location.hash.slice(1);if(h&&!V.some(x=>x.dataset.v===h)&&document.getElementById(h)){document.getElementById(h).focus();return}
const v=V.find(x=>x.dataset.v===h)||V[0];V.forEach(x=>x.hidden=x!==v);document.documentElement.lang=v.lang==='ga'?'ga':'en-IE';document.querySelectorAll('nav.open').forEach(n=>n.classList.remove('open'));document.querySelectorAll('.menu').forEach(b=>b.closeMenu());if(!first){scrollTo(0,0);v.querySelector('main').focus({preventScroll:true})}};
addEventListener('hashchange',()=>show());show(true)})()</script>'''
    write(V+'/index.html',f'''<!DOCTYPE html>
<html lang="en-IE"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Irish Islands Federation</title>
<meta name="claude:search" content="Bilingual website draft for Comhdháil Oileáin na hÉireann, the Irish Islands Federation. Read its history, policy work, news and submissions in English or Irish, browse a map and directory of inhabited offshore islands, see events and write to the Federation. Illustrated seascape in teal, peach and fuchsia.">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="assets/style.css"><script>document.documentElement.className='js'</script></head><body>
{secs}<script src="assets/site.js"></script>{router}</body></html>
''')
    print(len(IDS)*2,'pages built.','DRAFT' if DRAFT else 'LAUNCH')
if __name__=='__main__':main()
