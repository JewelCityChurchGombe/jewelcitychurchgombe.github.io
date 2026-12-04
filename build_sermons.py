#!/usr/bin/env python3
"""Builds transcripts/*.html and the Message archive grid on media.html.
Source: one .txt file per sermon in _txt/ with a header block:
Title: ... / Date: YYYY-MM-DD / Preacher: ... / Slug: ... / Key: ...
Add a new transcript by dropping a .txt file in _txt/ and re-running."""
import os, re, glob, html, datetime

OVERRIDES = {
 "s04": {"title": "The Beatitudes: God's Riches, Grace and Mercy"},
 "s06": {"title": "The Workings of God in Us and the Expression of His Life Through Us"},
 "s15": {"title": "The Treasures of God, the Life of the Spirit, and the Race of Faith"},
 "s32": {"title": "The Place That Feeds You"},
 "s41": {"date": "2026-10-11"},
}
PROGRAMMES = ["Revelation Hour","School of the Spirit","Sunday Service","Prayer Meeting","Prayer Retreat","Friday Prayers","Youth Service","Kumo Outreach"]

def meta(text):
    d={}
    for line in text.split("\n",6):
        if not line.strip(): break
        if ": " in line:
            k,v=line.split(": ",1); d[k.strip()]=v.strip()
    body=text.split("\n\n",1)[1] if "\n\n" in text else ""
    return d, body

def programme(body):
    head=" ".join(body.split("\n")[:20])

    for p in PROGRAMMES:
        if p.lower() in head.lower(): return p
    return ""

PROGRAM_BY_WEEKDAY={0:"School of the Spirit",2:"Revelation Hour",4:"Prayer Meeting",6:"Sunday Service"}
UNDATED_KEYS={"s51","s55","s56","s63","s65"}
import unicodedata
def programme_weekday(iso):
    y,m,dd=map(int,iso.split("-"))
    return PROGRAM_BY_WEEKDAY.get(datetime.date(y,m,dd).weekday(),"")
def programme_undated(body):
    t=unicodedata.normalize("NFKC"," ".join(body.split("\n")[:30])).lower()
    if re.search(r"\bsos\b",t) or "school of the spirit" in t: return "School of the Spirit"
    if "revelation hour" in t: return "Revelation Hour"
    if "sunday sermon" in t or "sunday service" in t: return "Sunday Service"
    if "prayer meeting" in t or "prayer retreat" in t: return "Prayer Meeting"
    return ""

def fmt_date(iso):
    y,m,dd=map(int,iso.split("-"))
    return datetime.date(y,m,dd).strftime("%A, %d %B %Y").replace(" 0"," ")

def fmt_short(iso):
    y,m,dd=map(int,iso.split("-"))
    return datetime.date(y,m,dd).strftime("%a %d %b %Y").replace(" 0"," ")

def excerpt(body,n=170):
    t=re.sub(r"[*_#>]","",body).replace("\n"," ")
    t=re.sub(r"\s{2,}"," ",t).strip()
    if len(t)<=n: return t
    cut=t[:n]
    return cut[:cut.rfind(" ")]+"…"

media=open("media.html").read()
header=media[media.index('<header class="site"'):media.index('</header>')+len('</header>')]
footer=media[media.index('<footer class="site"'):]

items=[]; used=set()
for path in sorted(glob.glob("_txt/*.txt")):
    d,body=meta(open(path).read())
    key=d.get("Key",os.path.basename(path)[:-4])
    ov=OVERRIDES.get(key,{})
    title=ov.get("title",d.get("Title","Untitled")).strip()
    date=ov.get("date",d.get("Date","")).strip()
    preacher=d.get("Preacher","").strip()
    slug=re.sub(r"[^a-z0-9]+","-",title.lower()).strip("-")[:60] or key
    if len(slug)==60 and "-" in slug: slug=slug[:slug.rfind("-")]
    while slug in used: slug=(slug+"-2")[:60]
    used.add(slug)
    items.append(dict(key=key,title=title,date=date,preacher=preacher,slug=slug,
                      prog=(programme_undated(body) if key in UNDATED_KEYS else programme_weekday(date)),body=body,words=len(body.split())))

items.sort(key=lambda x:(x["date"],x["key"]),reverse=True)

os.makedirs("transcripts",exist_ok=True)
for it in items:
    paras="".join(f"<p>{html.escape(p.strip())}</p>" for p in it["body"].split("\n\n") if p.strip())
    tag=f'<span class="s-tag">{html.escape(it["prog"])}</span>' if it["prog"] else ""
    pre=f'<p class="t-meta">Preached by {html.escape(it["preacher"])} &middot; {fmt_date(it["date"])}</p>' if it["preacher"] else f'<p class="t-meta">{fmt_date(it["date"])}</p>'
    page=f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(it["title"])} | Sermons | Jewel City Church, Gombe</title>
<meta name="description" content="Full transcript: {html.escape(it['title'])}. Jewel City Church, Gombe, {fmt_short(it['date'])}.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../styles.css">
<link rel="icon" href="../favicon.png">
</head>
<body>
{header.replace('href="media.html"','href="../media.html"').replace('href="index.html"','href="../index.html"').replace('href="about.html"','href="../about.html"').replace('href="leadership.html"','href="../leadership.html"').replace('href="ministries.html"','href="../ministries.html"').replace('href="give.html"','href="../give.html"').replace('href="contact.html"','href="../contact.html"').replace('src="logo-mark.png"','src="../logo-mark.png"').replace('src="site.js"','src="../site.js"').replace('class="active" href="../media.html"','href="../media.html" class="active"')}
<section class="pagehead"><div class="container transcript-head">
<p class="kicker" style="color:var(--gold-soft)">{fmt_short(it["date"])}{(' &middot; '+html.escape(it['prog'])) if it['prog'] else ''}</p>
<h1>{html.escape(it["title"])}</h1>
{pre}
</div></section>
<section class="section"><div class="container"><div class="transcript-body">{paras}</div>
<div class="back-link"><a href="../media.html">&larr; Back to all sermons</a></div>
</div></section>
{footer.replace('href="index.html"','href="../index.html"').replace('href="about.html"','href="../about.html"').replace('href="media.html"','href="../media.html"').replace('href="contact.html"','href="../contact.html"').replace('href="give.html"','href="../give.html"').replace('src="logo-mark.png"','src="../logo-mark.png"').replace('src="site.js"','src="../site.js"')}
</body>
</html>"""
    with open(f"transcripts/{it['slug']}.html","w") as f: f.write(page)

import glob as _glob
_written={f"transcripts/{it['slug']}.html" for it in items}
for _f in _glob.glob("transcripts/*.html"):
    if _f not in _written:
        os.remove(_f); print("removed stale:", _f)

cards=[]
for it in items:
    tag=f'<span class="s-tag">{html.escape(it["prog"])}</span>' if it["prog"] else ""
    cards.append(f'<a class="sermon-card" href="transcripts/{it["slug"]}.html"><span class="s-date">{fmt_short(it["date"])}</span>{tag}<h3>{html.escape(it["title"])}</h3><p>{html.escape(excerpt(it["body"]))}</p><span class="go">Read transcript &rarr;</span></a>')
grid="\n".join(cards)
PAGER_JS = """<script>
(function(){
  var cards=[].slice.call(document.querySelectorAll('.sermon-card')),per=12,page=0,
      pages=Math.ceil(cards.length/per),p=document.getElementById('sermon-pager');
  if(pages<2){return}
  function render(){
    cards.forEach(function(c,i){c.style.display=(i>=page*per&&i<(page+1)*per)?'':'none'});
    p.innerHTML='';
    function b(l,fn,dis,act){var e=document.createElement('button');e.textContent=l;e.disabled=dis;
      if(act)e.className='active';e.onclick=function(){fn();render()};p.appendChild(e)}
    b('\u2039 Prev',function(){page--},page===0);
    for(var i=0;i<pages;i++)(function(i){b(String(i+1),function(){page=i},false,i===page)})(i);
    b('Next \u203a',function(){page++},page===pages-1);
    var top=document.getElementById('archive-top');
    if(window.scrollY>top.offsetTop){window.scrollTo({top:top.offsetTop-70,behavior:'smooth'})}
  }
  render();
})();
</script>"""
archive=f'''<section class="section section-alt" id="archive-top"><div class="container">
<p class="kicker">Message archive</p>
<h2 style="font-size:2.1rem;margin-bottom:1rem">Sermon transcripts</h2>
<p class="lead">The full text of the messages preached in this house, from Pastor Shehu Makama and other ministers, newest first. Every new message is added here as soon as its transcript is ready.</p>
<div class="sermon-grid">
{grid}
</div>
<div class="pager" id="sermon-pager"></div>
{PAGER_JS}
<p style="margin-top:2rem;font-size:.95rem;color:var(--muted)">The daily devotional distills these same messages for each day &mdash; <a href="https://jewelcitychurchgombe.github.io/jewel-city-devotional/">browse the devotional archive</a>.</p>
</div></section>'''
start=media.index('<section class="section section-alt" id="archive-top">')
end=media.index('<footer class="site"')
open("media.html","w").write(media[:start]+archive+media[end:])
print("transcripts:",len(items),"| newest:",items[0]["date"],items[0]["title"][:40],"| oldest:",items[-1]["date"],items[-1]["title"][:40])
