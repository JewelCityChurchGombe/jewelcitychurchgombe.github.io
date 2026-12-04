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
 "s21": {"aliases": ["The Courtroom of Heaven: Understanding Righteousness, Judgment, and Divine Legal Order"]},
 "s33": {"title": "The Urgency to Pray and Shift"},
 "s29": {"title": "The Succession of the Seed: From Angelic Administration to the Commonwealth of the Nations"},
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

SMALL_CAPS=str.maketrans("ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘʀꜱᴛᴜᴠᴡxʏᴢ",
                          "ABCDEFGHIJKLMNOPRSTUVWXYZ")

def _fold(l):
    return unicodedata.normalize("NFKC", l.translate(SMALL_CAPS))

def _norm(x):
    x=x.replace("&"," and ")
    x=re.sub(r"\bthe\b","",x.lower())
    return re.sub(r"[^a-z0-9]","",x)

PROGS_LC=[p.lower() for p in PROGRAMMES]
MONTHS=r"(january|february|march|april|may|june|july|august|september|october|november|december)"
NAME_RE=r"(pst|pastor|rev|evang|evangelist|brother|bro|sis|sister|mr|mrs|dr|minister)"

def _label_preacher(tl):
    m=re.search(r"(?:preacher|speaker|minister|ministering)\s*[:|-]\s*([A-Za-z .'\-]{3,45})",tl)
    if m:
        n=m.group(1).strip().rstrip(".,")
        return n.title() if n.isupper() else n
    return None

def _title_word_preacher(tl):
    m=re.match(NAME_RE+r"\.?\s+([A-Za-z .'\-]{3,45})",tl)
    if not m: return None
    n=m.group(2).strip()
    for cut in ["|","\u2022","\u2014","\u2013",","]:
        if cut in n: n=n.split(cut)[0].strip()
    n=re.split(r"\s+"+MONTHS,n)[0].strip().rstrip(".,")
    if n.lower() in ("shumaka",): return True   # junk name: drop, don't reuse
    if not re.match(r"(pst|pastor|rev|sis|brother|bro|mr|mrs|dr|evang)",n.lower()): n="Pastor "+n
    return n.title() if n.isupper() else n

def _is_meta_line(line, title, aliases=()):
    """A header/front-matter line of the source document (church name, program,
    date, preacher, echoed title). Returns False to keep, 'PREACHER:<name>' or
    True to drop, 'TITLE' when the drop reason is a title echo."""
    l=_fold(line).strip()
    if not l: return True
    if len(l)>130: return False
    tl=l.lower()
    p=_label_preacher(tl)
    if p: return "PREACHER:"+p
    m=re.match(r"^by\s+(brother|pastor|pst|rev|mr|mrs|dr|sister|evangelist)\b\s*(.*)$",tl)
    if m:
        n=m.group(2).split("|")[0]
        n=re.split(r"\s+"+MONTHS,n)[0].strip().rstrip(".,")
        if not n: return True
        return "PREACHER:"+ (m.group(1).capitalize()+" "+n.title()).strip()
    m=re.match(r"^sunday sermon by\s+(.+)$",tl)
    if m:
        n=re.split(r"\s+\d",m.group(1))[0].strip().rstrip(".,")
        return "PREACHER:"+n.title()
    p=_title_word_preacher(tl)
    if p: return True if p is True else "PREACHER:"+p
    if re.match(r"^[A-Z][a-z]+(?: [A-Z][a-z']+){1,3}$",l) and len(l)<50:
        if not re.search(r"revelation|meekness|kingdom|spirit|heaven|faith|grace|mercy|righteous|lord|christ|jesus|god|prayer|glory|power|love|peace|truth|word|cross|church|gospel|light|fire|nation|dominion|counsel|watcher|altar|mantle|seed|gates|blessed|curse|wine|bread|water|hunger|youth|remembrance|manuscript|sermon|notes|introduction|scripture|subtitle|theme|testimony",tl):
            return "PREACHER:"+l
    if "jewel city" in tl: return True
    if re.match(r"^(programme|program|event|theme|topic|date|time|venue)\b",tl) and len(l)<90: return True
    if re.match(r"^sermon( notes| manuscript)?$|^manuscript$",tl): return True
    for prog in PROGS_LC:
        if tl.startswith(prog) and len(l)<90: return True
        if prog in tl and re.search(r"\d{1,2}(st|nd|rd|th)?\s+"+MONTHS+r"\b|\b(mon|tues|wednes|thurs|fri|satur|sun)day\b",tl) and len(l)<110: return True
    if re.match(r"^sos\b",tl) and len(l)<60: return True
    if re.match(r"^sunday sermon\b",tl) and len(l)<70: return True
    if re.match(r"^a?\s*(mon|tues|wednes|thurs|fri|satur|sun)day\b",tl) and re.search(r"\d",l): return True
    if re.match(r"^(jan|feb|mar|apr|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{1,2},?\s+\d{4}$",tl): return True
    if re.search(r"\d{1,2}(st|nd|rd|th)?\s+"+MONTHS+r"\b",tl) and len(l)<80: return True
    if re.match(r"^\d{1,3}$",l): return True
    if re.match(r"^page\s+\d+(\s+of\s+\d+)?$",tl): return True
    if "sermon manuscript" in tl: return True
    if re.search(r"refined manuscript|prepared from the suppl",tl): return True
    nt=_norm(l)
    for t in (title,)+tuple(aliases):
        tt=_norm(t)
        if nt and tt and (nt==tt or (len(l)<120 and tt in nt) or (len(l)<120 and (nt.startswith(tt[:20]) or tt.startswith(nt[:20])))): return "TITLE"
    return False

def clean_body(body, title, aliases=()):
    """Drop the source document's own header block (repeated church/program/date/
    preacher/title lines) from the start of the body, plus page-number footers, so
    every transcript page opens on the sermon content itself."""
    paras=body.split("\n\n"); out=[]; stop=len(paras); preacher=None
    for idx,p in enumerate(paras):
        if idx>=8: stop=idx; break
        keep=[]; prev=None
        for l in p.split("\n"):
            m=_is_meta_line(l,title,aliases)
            if m:
                if isinstance(m,str) and m.startswith("PREACHER:") and preacher is None: preacher=m[9:]
                prev="TITLE" if m=="TITLE" else None
                continue
            # a short all-caps line right after a stripped title echo is a wrapped
            # title fragment ("OF GOD TO PERFECTION"), not content
            if prev=="TITLE" and not keep and l.strip().isupper() and len(l.strip())<45 and not re.search(r"\d",l):
                continue
            keep.append(l); prev=None
        if keep:
            out.append("\n".join(keep)); stop=idx+1; break
    final=[]
    for p in out+paras[stop:]:
        lines=[]
        for l in p.split("\n"):
            lf=_fold(l).strip()
            if re.match(r"^\d{1,3}$",lf) or re.match(r"^page\s+\d+(\s+of\s+\d+)?$",lf.lower()) or ("jewel city" in lf.lower() and re.search(r"page\s+\d+",lf.lower())):
                continue
            lines.append(l)
        p="\n".join(lines)
        if p.strip(): final.append(p)
    return "\n\n".join(final), preacher


def fmt_par(p):
    t=html.escape(p.strip())
    t=re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t=re.sub(r"\*([^*]+)\*", r"<strong>\1</strong>", t)
    return t.replace("*","")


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
    title=ov.get("title",d.get("Title","Untitled")).strip().strip("*").strip()
    date=ov.get("date",d.get("Date","")).strip()
    preacher=d.get("Preacher","").strip()
    body,found=clean_body(body,title,ov.get("aliases",()))
    preacher=preacher or found or ""
    slug=re.sub(r"[^a-z0-9]+","-",title.lower()).strip("-")[:60] or key
    if len(slug)==60 and "-" in slug: slug=slug[:slug.rfind("-")]
    while slug in used: slug=(slug+"-2")[:60]
    used.add(slug)
    items.append(dict(key=key,title=title,date=date,preacher=preacher,slug=slug,
                      prog=(programme_undated(body) if key in UNDATED_KEYS else programme_weekday(date)),body=body,words=len(body.split())))

items.sort(key=lambda x:(x["date"],x["key"]),reverse=True)

os.makedirs("transcripts",exist_ok=True)
for it in items:
    paras="".join(f"<p>{fmt_par(p)}</p>" for p in it["body"].split("\n\n") if p.strip())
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
