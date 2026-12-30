"""Rebuilds hotel pages, region pages, homepage cards, closures table and sitemap from facts.py and index.html's hotel data.
Run from the repo root: python3 _build/build.py"""
import re,json,html,math,os,sys,datetime
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from facts import F,A,AIR,GEO,REG,MERGED
e=lambda x:html.escape(x,quote=False); q=lambda x:html.escape(x,quote=True)
S='https://kidsclubstay.com'; BR='Kids Club Stay'; TAG="Europe's family hotels with real kids' clubs"
CHECK='December 2026'; TODAY='2026-12-30'
rd=lambda p:open(p,encoding='utf-8').read()
def wr(p,s): open(p,'w',encoding='utf-8').write(s)
idx=rd('index.html')
DR=r'(<script[^>]*id="hotel-data"[^>]*>)(.*?)(</script>)'
data=json.loads(re.search(DR,idx,re.S).group(2))
def km(a,b,c,d):
    p=math.pi/180;x=math.sin((c-a)*p/2)**2+math.cos(a*p)*math.cos(c*p)*math.sin((d-b)*p/2)**2
    return 12742*math.asin(math.sqrt(x))
def label(s): return 'Exceptional' if s>=9.5 else 'Excellent' if s>=9 else 'Very good' if s>=8.5 else 'Good' if s>=8 else 'Mixed'
def cls(s): return 'score-green' if s>=9 else 'score-teal' if s>=8 else 'score-grey'
ENG={'club':"Yes, reported for kids' club staff",'mixed':'Mixed or conditional reports','hotel':'Hotel staff yes; kids\' club not confirmed','unknown':'Not confirmed'}
ENGS={'club':"English in kids' club",'mixed':'English: mixed reports','hotel':'English: hotel staff','unknown':'English: not confirmed'}
def join(l,w='and'): return l[0] if len(l)==1 else ', '.join(l[:-1])+f' {w} '+l[-1]
def reg_of(area):
    for s,(n,l,ar,t) in REG.items():
        if s!='italy' and area in ar: return s
    return 'italy'
for h in data:
    f=F[h['slug']]; kc=h['kids_club']
    if 'name' in f: h['name']=f['name']
    if 'sub' in f: h['subregion']=f['sub']
    if h['slug'] in GEO: h['lat'],h['lng']=GEO[h['slug']]
    n=sum(x[3] for x in f['scores'])
    h['review_score']=round(sum(x[1]/x[2]*10*x[3] for x in f['scores'])/n,1)
    h['review_count']=n; h['review_label']=label(h['review_score'])
    h['review_sources']=[{'site':a,'score':b,'out_of':c,'reviews':d} for a,b,c,d in f['scores']]
    if 'ages' in f: kc['ages']=f['ages']
    if 'hours' in f: kc['hours']=f['hours']
    kc.pop('staff_languages',None); kc['english']=f['english']; kc['english_note']=f['eng']
    kc['status']='partly published' if 'not published' in (kc['ages']+kc['hours']).lower() else 'published'
    kc['checked']='2026-12'
    ap=[(c,A[c][0],int(round(km(h['lat'],h['lng'],A[c][1],A[c][2]),-1))) for c in AIR[h['slug']]]
    h['airport']={'primary':f'{ap[0][1]} ({ap[0][0]})','others':[f'{b} ({c})' for c,b,_ in ap[1:]]}
    h['_ap']=ap; h['region']=reg_of(h['area'])
    h['transport_note']=f"Nearest main railway station: {f['station']}."
    h.pop('profile_source',None)

HEAD=lambda t,d,c,img,up:f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(t)}</title>
<meta name="description" content="{q(d)}">
<link rel="canonical" href="{S}/{c}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{BR}">
<meta property="og:title" content="{q(t)}">
<meta property="og:description" content="{q(d)}">
<meta property="og:url" content="{S}/{c}">
<meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{q(t)}">
<meta name="twitter:description" content="{q(d)}">
<meta name="twitter:image" content="{img}">
<link rel="stylesheet" href="{up}assets/style.css">
'''
HDR=f'''<header class="site-header">
  <a href="/" class="logo">{BR}<span class="logo-sub">{TAG}</span></a>
  <nav aria-label="Main">
    <a href="/">Search</a>
    <a href="/about">About</a>
    <a href="/articles/kids-club-hotel-closures-ski-season">Seasonal closures</a>
  </nav>
</header>'''
FT=f'''<footer class="site-footer">
  <div class="footer-inner">
    <div class="footer-brand">
      <a href="/" class="logo">{BR}</a>
      <p>An independent directory of family hotels with staffed kids' clubs, starting in Europe. Kids' club details come from hotel websites, hotel associations and guest reviews, last checked in {CHECK}. Please confirm anything your trip depends on with the hotel.</p>
    </div>
    <nav class="footer-nav" aria-label="Footer">
      <a href="/">Search all hotels</a>
      '''+'\n      '.join(f'<a href="/regions/{s}">{e(v[0])}</a>' for s,v in REG.items())+f'''
      <a href="/about">About</a>
      <a href="/contact">Contact</a>
      <a href="/privacy">Privacy &amp; affiliates</a>
    </nav>
  </div>
  <div class="footer-bottom">&copy; 2026 {BR} &middot; <a href="/image-credits" style="color:inherit">Photo credits</a></div>
</footer>'''
ld=lambda o:'<script type="application/ld+json">'+json.dumps(o,ensure_ascii=False).replace('</','<\\/')+'</script>\n'
crumbs=lambda l:{'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':S+u} for i,(n,u) in enumerate(l)]}
def title(base,opts):
    for o in opts:
        if len(base+o)<=62: return base+o
    return base+opts[-1]
def desc(*parts):
    out=''
    for p in parts:
        if len(out)+len(p)+1<=158: out=(out+' '+p).strip()
    return out
def lower1(s): return s[0].lower()+s[1:]
def card(h,lvl='h3'):
    tags=''.join(f'<li class="tag">{e(t)}</li>' for t in h['activity_tags'])
    return f'''<article class="card" data-slug="{h['slug']}">
      <img class="card-img" src="{h['image_url']}" alt="{q(h['image_alt'])}" width="500" height="333" loading="lazy">
      <div class="card-body">
        <div class="card-meta-row"><span class="score-badge {cls(h['review_score'])}">{h['review_score']}</span><span class="budget-badge">{h['budget_tier']} &middot; about {h['budget_est']}</span></div>
        <{lvl}><a href="/hotels/{h['slug']}">{e(h['name'])}</a></{lvl}>
        <p class="card-location">{e(h['subregion'])}, {h['country']}</p>
        <p class="note"><strong>Kids' club:</strong> {e(h['kids_club']['ages'])}<br><strong>{e(ENGS[h['kids_club']['english']])}</strong><br><strong>Airport:</strong> {e(h['airport']['primary'])}</p>
        <ul class="tag-list">{tags}</ul>
      </div>
    </article>'''

# ---- hotel pages
for h in data:
    s=h['slug'];f=F[s];kc=h['kids_club'];p=f'hotels/{s}.html';old=rd(p);n=h['name']
    fig=re.search(r'<figure class="hotel-photo">.*?</figure>',old,re.S).group(0)
    img=re.search(r'og:image" content="(.*?)"',old).group(1)
    book=html.unescape(re.search(r'class="cta" href="(.*?)"',old).group(1)); isb='booking.com' in book
    loc=f"{h['subregion']}, {h['country']}"; r=REG[h['region']]; ap=h['_ap']
    t=title(f['t'],[f": Kids' Club, Ages & Reviews | {BR}",f": Kids' Club & Reviews | {BR}",f": Kids' Club | {BR}",f" Kids' Club | {BR}",f" | {BR}"])
    d=desc(f"{n}: kids' club {lower1(kc['ages']) if len(kc['ages'])<60 else 'ages and hours'}.",f"Guest score {h['review_score']}/10 from {h['review_count']:,} reviews.",f"Nearest big airport {h['airport']['primary']}.",'English spoken in the club.' if kc['english']=='club' else '')
    faq=[(f"What ages does the kids' club at {n} take?",f"{kc['ages']}. Hours: {kc['hours']}. Checked {CHECK}; confirm with the hotel for your dates."),
         (f"Do the kids' club staff at {n} speak English?",f"{ENG[kc['english']]}. {f['eng']}"),
         (f"What is the nearest major airport to {n}?",f"{ap[0][1]} ({ap[0][0]}), about {ap[0][2]} km away in a straight line."+(f" {join([f'{b} ({c})' for c,b,_ in ap[1:]],'and')} {'are' if len(ap)>2 else 'is'} also practical." if len(ap)>1 else '')+f" The nearest main railway station is {f['station']}."),
         (f"When does {n} close?",h['closure_note'])]
    rows=''.join(f"<tr><td>{e(a)}</td><td>{b} / {c}</td><td>{k:,}</td></tr>" for a,b,c,k in f['scores'])
    src=join([f'<a href="{u}" rel="nofollow noopener">{e(a)}</a>' if u else e(a) for a,u in f['src']])
    near=[x for x in data if x['region']==h['region'] and x is not h]
    near=sorted(near,key=lambda x:km(h['lat'],h['lng'],x['lat'],x['lng']))[:3]
    hotel_ld={'@context':'https://schema.org','@type':'Hotel','name':n,'description':f['sum'],'image':img,'url':f'{S}/hotels/{s}','address':{'@type':'PostalAddress','addressLocality':h['subregion'],'addressCountry':{'Austria':'AT','Germany':'DE','Italy':'IT','Switzerland':'CH'}[h['country']]},'geo':{'@type':'GeoCoordinates','latitude':h['lat'],'longitude':h['lng']},'amenityFeature':[{'@type':'LocationFeatureSpecification','name':x,'value':True} for x in ["Kids' club"]+h['activity_tags']]}
    del hotel_ld['image']  # photo shows the area, not the hotel
    faq_ld={'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':a,'acceptedAnswer':{'@type':'Answer','text':b}} for a,b in faq]}
    btn='Check rates on Booking.com' if isb else 'Visit the hotel website'
    aps=''.join(f"<tr><th scope=\"row\">{'Nearest major airport' if i==0 else 'Also practical'}</th><td>{e(b)} ({c}), about {k} km in a straight line</td></tr>" for i,(c,b,k) in enumerate(ap))
    pg=HEAD(t,d,f'hotels/{s}',img,'../')+ld(hotel_ld)+ld(faq_ld)+ld(crumbs([('Search','/'),(r[0],f"/regions/{h['region']}"),(n,f'/hotels/{s}')]))+f'''</head>
<body>

{HDR}

<main class="hotel-profile">
  <p class="breadcrumb"><a href="/">Search</a> &rsaquo; <a href="/regions/{h['region']}">{e(r[0])}</a> &rsaquo; {e(n)}</p>
  <h1>{e(n)}</h1>
  <p class="meta">{e(loc)} &middot; {e(h['brand'])}</p>
  <div class="hotel-hero-row">
    <span class="score-badge {cls(h['review_score'])}" style="font-size:1rem;padding:6px 14px;">{h['review_score']} <span class="score-label">{h['review_label']}</span></span>
    <span class="budget-badge">{h['budget_tier']} &middot; about {h['budget_est']} a night (our estimate)</span>
    <a class="cta" href="{q(book)}" rel="nofollow sponsored">{btn} &rarr;</a>
  </div>
  {fig}
  <p class="hotel-summary">{e(f['sum'])}</p>

  <section>
    <h2>Kids' club</h2>
    <table class="fact-table">
      <tr><th scope="row">Ages</th><td>{e(kc['ages'])}</td></tr>
      <tr><th scope="row">Hours</th><td>{e(kc['hours'])}</td></tr>
      <tr><th scope="row">English spoken</th><td><strong>{e(ENG[kc['english']])}.</strong> {e(f['eng'])}</td></tr>
    </table>
    <p class="note">Sources: {src}. Checked {CHECK}. Hours can change by season, so confirm them for your dates.</p>
  </section>

  <section>
    <h2>Guest reviews</h2>
    <table class="fact-table score-table">
      <tr><th scope="col">Site</th><th scope="col">Score</th><th scope="col">Reviews</th></tr>
      {rows}
    </table>
    <p class="note">{'Combined score' if len(f['scores'])>1 else 'Score'}: {h['review_score']} out of 10, from {h['review_count']:,} reviews. We convert each site's score to a 10-point scale and weight it by number of reviews. Collected {CHECK}. <a href="/about#scores">How scores work</a>.</p>
  </section>

  <section>
    <h2>Getting there</h2>
    <table class="fact-table">
      {aps}
      <tr><th scope="row">Nearest main station</th><td>{e(f['station'])}</td></tr>
    </table>
    <p class="note">We list large airports with wide route networks. Small regional airports are left out.</p>
    <p>With luggage and car seats, a hire car is usually simplest. <a href="https://www.rentalcars.com/SearchResults.do?pickUpAirport={ap[0][0]}" rel="nofollow sponsored" class="cta-inline">Compare car hire from {e(ap[0][1])} &rarr;</a></p>
  </section>

  <section>
    <h2>Activities &amp; features</h2>
    <ul class="tag-list">{''.join(f'<li class="tag">{e(x)}</li>' for x in h['activity_tags'])}</ul>
  </section>

  <section>
    <h2>Questions parents ask</h2>
    {''.join(f'<h3>{e(a)}</h3><p>{e(b)}</p>' for a,b in faq)}
  </section>

  <section>
    <h2>Book</h2>
    <p><a class="cta" href="{q(book)}" rel="nofollow sponsored">{btn} &rarr;</a></p>
    <p class="note">Some booking links may earn us a commission at no extra cost to you. See our <a href="/privacy">affiliate disclosure</a>.</p>
  </section>

  <section>
    <h2>Similar hotels nearby</h2>
    <ul class="link-list">{''.join(f"<li><a href='/hotels/{x['slug']}'>{e(x['name'])}</a>, {e(x['subregion'])} ({x['review_score']}/10)</li>" for x in near)}</ul>
    <p><a href="/regions/{h['region']}">All family hotels in {e(r[1])}</a></p>
  </section>
</main>

{FT}

<script src="../assets/affiliate.js"></script>
</body>
</html>
'''
    wr(p,pg)

# ---- region pages and redirects
for s,(n,l,ar,txt) in REG.items():
    hs=sorted([h for h in data if h['area'] in ar],key=lambda h:-h['review_score'])
    img=hs[0]['image_url'].replace('/500px-','/1280px-') 
    t=title(f"{n}: Family Hotels with Kids' Clubs",[f" | {BR}",""])
    c=sum(h['kids_club']['english']=='club' for h in hs)
    d=desc(f"Compare {len(hs)} family hotels with staffed kids' clubs in {l}:","ages, hours, English, guest scores and nearest major airport.")
    trs=''.join(f"<tr><td><a href=\"/hotels/{h['slug']}\">{e(h['name'])}</a></td><td>{e(h['kids_club']['ages'])}</td><td>{e(ENG[h['kids_club']['english']])}</td><td>{e(h['airport']['primary'])}</td><td>{h['review_score']}</td></tr>" for h in hs)
    il={'@context':'https://schema.org','@type':'ItemList','name':f"Family hotels with kids' clubs in {l}",'itemListElement':[{'@type':'ListItem','position':i+1,'name':h['name'],'url':f"{S}/hotels/{h['slug']}"} for i,h in enumerate(hs)]}
    extra=' <a href="/regions/dolomites-south-tyrol">See only the Dolomites</a>.' if s=='italy' else ''
    wr(f'regions/{s}.html',HEAD(t,d,f'regions/{s}',img,'../')+ld(il)+ld(crumbs([('Search','/'),(n,f'/regions/{s}')]))+f'''</head>
<body>

{HDR}

<main>
  <p class="breadcrumb"><a href="/">Search</a> &rsaquo; {e(n)}</p>
  <h1>Family hotels with kids' clubs in {e(l)}</h1>
  <p>{e(txt)}{extra}</p>

  <h2>Compare the {len(hs)} hotels</h2>
  <div class="table-scroll" tabindex="0" role="region" aria-label="Comparison table">
  <table class="compare">
    <tr><th scope="col">Hotel</th><th scope="col">Kids' club ages</th><th scope="col">English</th><th scope="col">Nearest major airport</th><th scope="col">Score /10</th></tr>
    {trs}
  </table>
  </div>
  <p class="note">Sorted by combined guest score. Details checked {CHECK}. <a href="/about#scores">How scores work</a>.</p>

  <h2>The hotels</h2>
  <div class="card-grid">
    {"".join(card(h) for h in hs)}
  </div>
</main>

{FT}

</body>
</html>
''')
for a,b in MERGED.items():
    wr(f'regions/{a}.html',f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Moved: {e(REG[b][0])} | {BR}</title>
<meta http-equiv="refresh" content="0; url=/regions/{b}">
<link rel="canonical" href="{S}/regions/{b}">
</head>
<body><p>This page has moved to <a href="/regions/{b}">{e(REG[b][0])}</a>.</p></body>
</html>
''')

# ---- homepage
ranked=sorted(data,key=lambda h:(-h['review_score'],-h['review_count']))
ncl=sum(h['kids_club']['english']=='club' for h in data)
def cut(a,b,new,s):
    i=s.index(a);j=s.index(b,i);return s[:i]+new+s[j:]
pub=[{k:v for k,v in h.items() if not k.startswith('_')} for h in data]
idx=re.sub(DR,lambda m:m.group(1)+json.dumps(pub,ensure_ascii=False).replace('</','<\\/')+m.group(3),idx,flags=re.S)
idx=cut('<script type="application/ld+json">','</head>',ld({'@context':'https://schema.org','@type':'WebSite','name':BR,'alternateName':'KidsClubStay','url':S+'/','description':TAG,'publisher':{'@type':'Organization','name':BR,'url':S+'/'}})+ld({'@context':'https://schema.org','@type':'ItemList','itemListElement':[{'@type':'ListItem','position':i+1,'url':f"{S}/hotels/{h['slug']}",'name':h['name']} for i,h in enumerate(ranked)]}),idx)
ht=f"{BR}: Family Hotels in Europe with Kids' Clubs"; hd=f"Compare {len(data)} European family hotels with staffed kids' clubs: ages, hours, English-speaking childcare, guest scores and the nearest major airport."
for a,b in [(r'<title>.*?</title>',f'<title>{e(ht)}</title>'),(r'(<meta name="description" content=").*?"',rf'\g<1>{q(hd)}"'),(r'(<meta (?:property="og:title"|name="twitter:title") content=").*?"',rf'\g<1>{q(ht)}"'),(r'(<meta (?:property="og:description"|name="twitter:description") content=").*?"',rf'\g<1>{q(hd)}"')]: idx=re.sub(a,b,idx,flags=re.S)
idx=re.sub(r'<header class="site-header">.*?</header>',lambda m:HDR,idx,flags=re.S)
idx=re.sub(r'<h1>.*?</h1>',"<h1>Family hotels in Europe with real kids' clubs</h1>",idx,count=1,flags=re.S)
idx=re.sub(r'<p class="hero-sub">.*?</p>',f'<p class="hero-sub">{len(data)} hotels in the Alps and Italy, with club ages, hours, guest scores and major airports</p>',idx,flags=re.S)
idx=re.sub(r'<label class="english-toggle">.*?</label>',f'''<label class="english-toggle">
      <input type="checkbox" id="english-club">
      English reported in the kids' club ({ncl} hotels)
    </label>''',idx,flags=re.S)
idx=cut('<section class="results-section"','<!-- ── RANKINGS',f'''<section class="results-section" id="results-section">
  <div class="section-inner">
    <h2>All hotels</h2>
    <p id="result-count" class="note" role="status">{len(data)} hotels, highest guest score first.</p>
    <div id="results" class="card-grid">
    {"".join(card(h) for h in ranked)}
    </div>
  </div>
</section>

''',idx)
top=[h for h in ranked if h['review_count']>=200][:8]
idx=cut('<section class="rankings-section">','<!-- ── MAP',f'''<section class="rankings-section">
  <div class="section-inner">
    <h2>Top rated hotels</h2>
    <p class="section-sub">Combined guest scores from Tripadvisor, HolidayCheck, Booking.com and Google. Hotels with at least 200 reviews, collected {CHECK}.</p>
    <div class="rankings-scroll" tabindex="0" role="region" aria-label="Top rated hotels">
    {"".join(f"""<a class="rank-link" href="/hotels/{h['slug']}"><div class="rank-card"><div class="rank-number">#{i+1}</div><div class="rank-name">{e(h['name'])}</div><div class="rank-meta">{e(h['subregion'])}</div><div class="rank-bottom"><span class="score-badge {cls(h['review_score'])}">{h['review_score']}</span><span class="rank-meta">{h['review_count']:,} reviews</span></div></div></a>""" for i,h in enumerate(top))}
    </div>
  </div>
</section>

<section class="regions-section">
  <div class="section-inner">
    <h2>Browse by region</h2>
    <ul class="region-links">{"".join(f'<li><a href="/regions/{s}">{e(v[0])}</a></li>' for s,v in REG.items())}</ul>
  </div>
</section>

''',idx) if 'regions-section' not in idx else idx
if 'contact-section">' in idx and '<form' in idx:
    idx=cut('<section class="contact-section">','<!-- ── FOOTER','''<section class="contact-section" id="contact">
  <div class="section-inner">
    <h2>Get in touch</h2>
    <p>Questions about a hotel, or something here that is out of date? Tell us and we will look into it.</p>
    <p><a class="btn-primary" href="/contact">Contact us</a></p>
  </div>
</section>

''',idx)
idx=cut('<footer class="site-footer">','\n\n<!-- ── DATA',FT,idx)
if '<main' not in idx:
    idx=idx.replace('<!-- ── HERO ── -->','<main class="home">\n<!-- ── HERO ── -->',1).replace('<!-- ── FOOTER ── -->','</main>\n\n<!-- ── FOOTER ── -->',1)
idx=re.sub(r'(<option value="">)All of Europe','\\1All regions',idx)
wr('index.html',idx)

# ---- other pages: header, footer, brand
for p in ['about.html','contact.html','privacy.html','404.html','image-credits.html']+['articles/'+x for x in os.listdir('articles')]:
    s=rd(p)
    s=re.sub(r'<header.*?</header>',lambda m:HDR,s,flags=re.S)
    s=re.sub(r'<footer.*?</footer>',lambda m:FT,s,flags=re.S)
    s=s.replace('Family Hotels Europe',BR)
    if 'closures-ski' in p:
        tr=''.join(f"<tr><td><a href=\"/hotels/{h['slug']}\">{e(h['name'])}</a></td><td>{e(h['subregion'])}</td><td>{e(h['closure_note'])}</td></tr>" for h in sorted(data,key=lambda h:h['name']))
        s=re.sub(r'<table class="compare">.*?</table>',lambda m:f'<table class="compare">\n    <tr><th scope="col">Hotel</th><th scope="col">Location</th><th scope="col">What we know</th></tr>\n    {tr}\n  </table>',s,flags=re.S)
    wr(p,s)

# ---- sitemap
urls=['','about','contact','privacy','image-credits']+['articles/'+x[:-5] for x in sorted(os.listdir('articles'))]+['regions/'+s for s in REG]+['hotels/'+h['slug'] for h in data]
wr('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{S}/{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in urls)+'</urlset>\n')
print(len(data),'hotels',ncl,'English in club;',len(urls),'urls')
