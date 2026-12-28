from pathlib import Path
from urllib.parse import quote
import re, json, csv, posixpath, html
from cities import cities
from models import models
from hubs import hubs
from depth import city_depth,model_depth,hub_depth
ROOT=Path(__file__).resolve().parents[2]
ASSETS=json.loads((ROOT/'seo/photo-sources.json').read_text())
NUMBER='6281393547004'; DEV='6282213028718'; ADDRESS='Jl. Sidomukti No.69, Cemani, Kec. Grogol, Kabupaten Sukoharjo, Jawa Tengah 57552'
MAP='https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3954.907317480957!2d110.8051758!3d-7.585066899999998!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x2e7a17b779e46ddf%3A0x2227c6898b0a75d2!2sNagamas%20Cemani%20Grogol!5e0!3m2!1sen!2sid!4v1798427773173!5m2!1sen!2sid'
# Source user: 081393547004 -> 62 + 81393547004. No other sales number.
SITE='Sales Motor Honda Soloraya — Mas Yusuf'
GTM_HEAD='<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-W2R7Q94F"></script><script>window.dataLayer = window.dataLayer || []; function gtag(){dataLayer.push(arguments);} gtag(\'js\', new Date());</script>'
UPDATED_ISO='2026-12-28'
UPDATED_TEXT='28 Desember 2026'
def og_slug(page):return page.strip('/').replace('/','-') or 'home'
def og_path(page):return 'assets/og/'+og_slug(page)+'.jpg'
def e(s):return html.escape(str(s),quote=True)
def rel(page,dest):
 if dest.startswith(('https://','http://','mailto:','tel:','#')):return dest
 loc=dest.split('#',1)
 t=loc[0].strip('/')
 if not t: target='.'
 else:target=t
 src=page.strip('/') or '.'
 result=posixpath.relpath(target,src)
 if dest.endswith('/') or not t: result=result.rstrip('/')+'/'
 if len(loc)>1:result+='#'+loc[1]
 return result
def link(page,target,label,cls=''):return f'<a href="{e(rel(page,target))}"'+(f' class="{e(cls)}"' if cls else '')+f'>{e(label)}</a>'
def rich(page,s):
 # Markdown links are internal paths, all rendered as crawlable static anchor elements.
 out=[];at=0
 for m in re.finditer(r'\[([^\]]+)\]\(([^)]+)\)',s):
  out.append(e(s[at:m.start()]));out.append(link(page,m.group(2),m.group(1)));at=m.end()
 out.append(e(s[at:]));return ''.join(out)
def wa(page,context=''):
 return 'https://wa.me/'+NUMBER+'?text='+quote('Halo mas Juki Yusuf, '+(context or 'saya ingin konsultasi motor Honda baru di Soloraya. Mohon informasi harga, ketersediaan, dan cara pembeliannya.'))
def cta(page,context,label='Chat Mas Yusuf',style=''):
 return f'<a class="btn {e(style)}" href="{e(wa(page,context))}" target="_blank" rel="noopener noreferrer">{e(label)} <span aria-hidden="true">→</span></a>'
def photo(page,k,hero=False):
 data=ASSETS[k]; m=models[k]; alt=f'Foto referensi {m["name"]} ({m["category"].replace("•","-")})'
 widths=[w for w in (480,800,1200) if w<data['width']]+[data['width']]
 parts=[]
 for w in widths:
  fname=f'{k}-{w}.webp' if w!=data['width'] else f'{k}.webp'
  if not (ROOT/'assets'/'img'/fname).exists():raise SystemExit(f'Missing assets/img/{fname}; run tools/source/make_assets.py first')
  parts.append(f'{rel(page,"assets/img/"+fname)} {w}w')
 path=rel(page,'assets/img/'+k+'.webp');attr='fetchpriority="high"' if hero else 'loading="lazy" decoding="async"'
 sizes='(max-width: 720px) 92vw, 520px' if hero else '(max-width: 380px) 92vw, (max-width: 720px) 45vw, (max-width: 1020px) 30vw, 280px'
 return f'<img src="{e(path)}" srcset="{e(", ".join(parts))}" sizes="{e(sizes)}" alt="{e(alt)}" width="{data["width"]}" height="{data["height"]}" {attr}>'
def credit(k):
 p=ASSETS[k]; s=('<a href="'+e(p['source'])+'" target="_blank" rel="noopener noreferrer">PT Astra Honda Motor</a> — foto referensi, bukan stok aktual.' if k!='cbr' else '<a href="'+e(p['source'])+'" target="_blank" rel="noopener noreferrer">Chanokchon / Wikimedia Commons</a> · <a href="'+e(p['license'])+'">CC BY-SA 4.0</a> · CBR150R ABS 2021, Thailand · diubah ukuran/format.')
 return s
def card_model(page,k):
 d=models[k];return f'<article class="card"><div class="pic">{photo(page,k)}</div><div class="card-content"><div class="tag">{e(d["category"])}</div><h3>{e(d["name"])}</h3><p>{e(d["hero"].split(". ")[0]+".")}</p>{link(page,"motor-honda/"+k+"/","Lihat detail "+d["name"]+" →","text-link")}<span class="photo-credit">{credit(k)}</span></div></article>'
def card_city(page,k):
 d=cities[k];return f'<article class="card area"><div class="card-content"><div class="tag">Area layanan</div><h3>{e(d["name"])}</h3><p>{e(d["hero"])}</p>{link(page,"wilayah/"+k+"/","Layanan "+d["short"]+" →","text-link")}</div></article>'
def cards(title,lead,inner,soft=False,four=False):
 return f'<section class="section {"soft" if soft else ""}"><div class="container"><h2>{e(title)}</h2><p class="lead">{e(lead)}</p><div class="grid {"four" if four else ""}">{inner}</div></div></section>'
def chip(page,target,label):return link(page,target,label,'chip')
def breadcrumbs(page,kind,name):
 if not page:return []
 nodes=[('','Beranda')]
 if kind=='city':nodes.append(('wilayah/','Wilayah'))
 if kind=='product':nodes.append(('motor-honda/','Motor Honda'))
 nodes.append((page,name));return nodes
def bc_html(page,bc):
 if not bc:return ''
 return '<nav class="crumb" aria-label="Breadcrumb">'+ ' / '.join(link(page,x,n) if x!=page else '<span aria-current="page">'+e(n)+'</span>' for x,n in bc)+'</nav>'
def hero(page,kind,data,title,context,bc):
 img=data['image'] if kind!='product' else page.strip('/').split('/')[-1]
 if kind=='city':kicker='Area layanan · '+data['short']
 elif kind=='product':kicker=data['category']
 elif not page:kicker='Sales Honda · Solo Raya'
 else:kicker='Sales Mas Yusuf · Solo Raya'
 secondary=link(page,'motor-honda/','Lihat katalog motor','btn outline') if kind!='product' else link(page,'wilayah/','Lihat wilayah layanan','btn outline')
 return f'''<section class="hero {"home" if not page else ""}"><div class="container">{bc_html(page,bc)}<div class="hero-layout"><div><p class="kicker">{e(kicker)}</p><h1>{e(title)}</h1><p>{e(data['hero'])}</p><div class="actions">{cta(page,context,'Konsultasi WhatsApp')}{secondary}</div><div class="hero-small"><span class="dot"></span>WhatsApp Mas Yusuf: 0813-9354-7004 · pesan 24 jam</div></div><figure class="hero-visual"><div class="image-bg">{photo(page,img,True)}</div><figcaption>{credit(img)}</figcaption></figure></div></div></section>'''
def statusstrip():
 return '''<div class="statusstrip"><div class="container"><div><b>Pembelian cash & kredit</b><small>Penawaran dikonfirmasi sesuai tipe dan domisili</small></div><div><b>7 wilayah Solo Raya</b><small>Dealer fisik di Cemani, Sukoharjo</small></div><div><b>Showroom 08.00–17.00 WIB</b><small>Senin–Minggu · pesan WhatsApp 24 jam</small></div></div></div>'''
def faqs(data):
 return '<div class="faqs" id="faq"><h2>Pertanyaan yang sering diajukan</h2>'+''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q,a in data['faq'])+'</div>'
def specs(data):
 rows=data.get('specs',[]);return '<table class="specs"><caption>Spesifikasi dan tipe rujukan '+e(data['name'])+'</caption><tbody>'+''.join(f'<tr><th scope="row">{e(k)}</th><td>{e(v)}</td></tr>' for k,v in rows)+'</tbody></table><p class="source-note">Rujukan: <a href="'+e(data['source'])+'" target="_blank" rel="noopener noreferrer">informasi resmi Honda</a> dan <a href="'+e(data['source2'])+'" target="_blank" rel="noopener noreferrer">sumber pendukung</a>. Periksa versi dan tipe unit aktual sebelum transaksi.</p>'
def side(page,context,kind,data):
 if kind=='city': related=[('wilayah/','Induk: area layanan Soloraya')]+[('motor-honda/'+k+'/',models[k]['name']) for k in data['recs']]+[('pembelian-cash/','Panduan cash'),('kredit-motor-honda/','Panduan kredit')]
 elif kind=='product': related=[('motor-honda/','Induk: katalog motor Honda')]+[('motor-honda/'+k+'/',models[k]['name']) for k in data['compare']]+[('wilayah/'+k+'/',cities[k]['name']) for k in data['areas']]
 elif page=='lokasi-dealer/': related=[('wilayah/sukoharjo/','Layanan Sukoharjo'),('wilayah/','Wilayah penjualan'),('motor-honda/','Katalog'),('pembelian-cash/','Panduan cash'),('kredit-motor-honda/','Panduan kredit')]
 else: related=[('motor-honda/','Katalog motor'),('wilayah/','Wilayah penjualan'),('pembelian-cash/','Pembelian cash'),('kredit-motor-honda/','Kredit motor'),('lokasi-dealer/','Alamat showroom')]
 related=[(t,n) for t,n in related if t!=page]
 return f'<aside class="sidebar"><h2>Butuh informasi penawaran?</h2><p>Mas Yusuf membantu konsultasi berdasarkan model, varian, wilayah dan cara pembayaran.</p>{cta(page,context,"Tanya Mas Yusuf","green")}<h3 style="font-size:17px;margin:25px 0 7px">Jelajahi informasi terkait</h3><ul>'+''.join(f'<li>{link(page,t,n)}</li>' for t,n in related)+'</ul></aside>'
def mapbox(page):
 return f'''<section class="section"><div class="container"><div class="map-block"><div><p class="kicker">Lokasi dealer</p><h2>Dealer Cemani, Grogol</h2><p>{e(ADDRESS)}</p><p><strong>Senin–Minggu</strong><br>08.00–17.00 WIB</p><div class="actions">{cta(page,"saya ingin mengonfirmasi jadwal kunjungan ke dealer Cemani.","Atur kunjungan")}<a class="btn outline" href="https://www.google.com/maps/search/?api=1&amp;query=Nagamas+Cemani+Grogol" rel="noopener noreferrer" target="_blank">Buka Maps</a></div></div><div class="map-frame"><iframe src="{e(MAP)}" width="600" height="450" loading="lazy" allowfullscreen referrerpolicy="strict-origin-when-cross-origin" title="Peta lokasi Nagamas Cemani Grogol"></iframe></div></div></div></section>'''
def article_content(page,data,depth,kind,context):
 sections=data['sections']+[depth]
 items=[]
 for i,(h,p) in enumerate(sections,1):
  items.append(f'<h2 id="bagian-{i}">{e(h)}</h2><p>{rich(page,p)}</p>')
 toc='<nav class="toc" aria-label="Daftar isi"><h2>Dalam halaman ini</h2><ul>'+''.join(f'<li><a href="#bagian-{i}">{e(h)}</a></li>' for i,(h,p) in enumerate(sections,1))+'<li><a href="#faq">Pertanyaan umum</a></li></ul></nav>'
 extra=f'<h2>Contoh pertimbangan pembeli</h2><p>{e(data["extra"])}</p>' if data.get('extra') else ''
 meta=f'<p class="article-meta">Ditulis dan dikelola oleh <strong>Mas Yusuf</strong>, Sales Motor Honda Soloraya · Terakhir diperbarui <time datetime="{UPDATED_ISO}">{UPDATED_TEXT}</time></p>'
 return f'<section class="article-section"><div class="container layout"><article class="article"><p class="opening">{e(data["intro"])}</p>{meta}{specs(data) if kind=="product" else ""}{toc}{"".join(items)}{extra}{faqs(data)}</article>{side(page,context,kind,data)}</div></section>'
def banner(page,context):
 return f'<section class="banner-space"><div class="container"><div class="cta-band"><div><h2>Siap konsultasi motor Honda?</h2><p>Sebutkan tipe, domisili, dan cash atau kredit agar penawaran dapat diperiksa.</p></div>{cta(page,context,"Chat Mas Yusuf")}</div></div></section>'
def schema(page,kind,data,title,desc,bc):
 def u(path):return rel(page,path)
 root=u('')
 og_img=u(og_path(page))
 # URLs are relative until production deploy; configure.py converts to absolute + canonical.
 biz={'@type':['AutoDealer','LocalBusiness'],'@id':root+'#sales','name':SITE,'description':'Kontak konsultasi penjualan motor Honda baru cash dan kredit untuk Solo Raya. Lokasi dealer Cemani, Grogol, Sukoharjo.','telephone':'+62-813-9354-7004','image':u('assets/og/home.jpg'),'logo':{'@type':'ImageObject','url':u('assets/logo.png'),'width':512,'height':512},'address':{'@type':'PostalAddress','streetAddress':'Jl. Sidomukti No.69, Cemani, Kecamatan Grogol','addressLocality':'Sukoharjo','addressRegion':'Jawa Tengah','postalCode':'57552','addressCountry':'ID'},'geo':{'@type':'GeoCoordinates','latitude':-7.5850669,'longitude':110.8051758},'hasMap':'https://www.google.com/maps/search/?api=1&query=Nagamas+Cemani+Grogol','openingHoursSpecification':{'@type':'OpeningHoursSpecification','dayOfWeek':['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'],'opens':'08:00','closes':'17:00'},'areaServed':[{'@type':'City','name':d['name']} for d in cities.values()],'contactPoint':{'@type':'ContactPoint','telephone':'+62-813-9354-7004','contactType':'sales','availableLanguage':['Indonesian','id']},'currenciesAccepted':'IDR','employee':{'@id':root+'#mas-yusuf'},'url':root}
 person={'@type':'Person','@id':root+'#mas-yusuf','name':'Mas Yusuf','jobTitle':'Sales Motor Honda','telephone':'+62-813-9354-7004','worksFor':{'@id':root+'#sales'}}
 ws={'@type':'WebSite','@id':root+'#website','name':SITE,'description':'Informasi dan konsultasi penjualan motor Honda baru cash dan kredit untuk Solo Raya.','url':root,'inLanguage':'id-ID','publisher':{'@id':root+'#sales'}}
 pt='CollectionPage' if page in ['wilayah/','motor-honda/'] else 'ContactPage' if page=='lokasi-dealer/' else 'WebPage'
 wp={'@type':pt,'@id':'./#page','url':'./','name':title,'description':desc,'isPartOf':{'@id':root+'#website'},'inLanguage':'id-ID','about':{'@id':root+'#sales'},'author':{'@id':root+'#mas-yusuf'},'datePublished':UPDATED_ISO,'dateModified':UPDATED_ISO,'primaryImageOfPage':{'@type':'ImageObject','url':og_img,'width':1200,'height':630}}
 faq={'@type':'FAQPage','@id':'./#faq','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in data['faq']]}
 graph=[biz,person,ws,wp,faq]
 if bc:graph.append({'@type':'BreadcrumbList','@id':'./#breadcrumb','itemListElement':[{'@type':'ListItem','position':i,'name':n,'item':u(t)} for i,(t,n) in enumerate(bc,1)]});wp['breadcrumb']={'@id':'./#breadcrumb'}
 if kind=='product':
  k=page.strip('/').split('/')[-1]; pr={'@type':'Product','@id':'./#product','name':data['name'],'description':data['hero'],'brand':{'@type':'Brand','name':'Honda'},'category':data['category'],'image':[u('assets/img/'+k+'.webp'),og_img],'url':'./'}
  graph.append(pr);wp['mainEntity']={'@id':'./#product'}
 elif kind=='city' or page in ['pembelian-cash/','kredit-motor-honda/']:
  svc={'@type':'Service','@id':'./#service','name':title,'serviceType':'Konsultasi penjualan motor Honda baru' if kind=='city' else ('Informasi pembelian tunai motor Honda' if page=='pembelian-cash/' else 'Konsultasi awal pengajuan kredit motor Honda'),'provider':{'@id':root+'#sales'},'areaServed':{'@type':'City','name':data['name']} if kind=='city' else [{'@type':'City','name':d['name']} for d in cities.values()],'description':data['hero'],'url':'./'};graph.append(svc);wp['mainEntity']={'@id':'./#service'}
 elif page=='wilayah/':
  graph.append({'@type':'ItemList','@id':'./#areas','numberOfItems':len(cities),'itemListElement':[{'@type':'ListItem','position':i,'name':d['name'],'item':u('wilayah/'+k+'/')} for i,(k,d) in enumerate(cities.items(),1)]});wp['mainEntity']={'@id':'./#areas'}
 elif page=='motor-honda/':
  graph.append({'@type':'ItemList','@id':'./#models','numberOfItems':len(models),'itemListElement':[{'@type':'ListItem','position':i,'name':d['name'],'item':u('motor-honda/'+k+'/')} for i,(k,d) in enumerate(models.items(),1)]});wp['mainEntity']={'@id':'./#models'}
 return {'@context':'https://schema.org','@graph':graph}
def head(page,title,desc,og_alt,sch):
 og=rel(page,og_path(page))
 return f'''<!doctype html><html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><meta name="author" content="Mas Yusuf"><meta name="robots" content="index,follow,max-image-preview:large"><meta name="theme-color" content="#c51224">{GTM_HEAD}<meta name="google-site-verification" content="ZPu36xzNsaAJ5hO6p4DUAMT2NjtA0fvmGnyfibw-B1U"><!-- SEO:PRODUCTION:START --><!-- SEO:PRODUCTION:END --><meta property="og:type" content="website"><meta property="og:site_name" content="{e(SITE)}"><meta property="og:locale" content="id_ID"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{e(og)}"><meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{e(og_alt)}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{e(og)}"><meta name="twitter:image:alt" content="{e(og_alt)}"><link rel="icon" type="image/svg+xml" href="{e(rel(page,'assets/favicon.svg'))}"><link rel="stylesheet" href="{e(rel(page,'assets/style.css'))}"><script type="application/ld+json">{json.dumps(sch,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')}</script><script>document.documentElement.classList.add('js')</script><script src="{e(rel(page,'assets/nav.js'))}" defer></script></head>'''
def wrap(page,title,desc,og_alt,sch,body,context):
 nav=[('','Beranda'),('motor-honda/','Motor Honda'),('wilayah/','Wilayah'),('pembelian-cash/','Cash'),('kredit-motor-honda/','Kredit'),('lokasi-dealer/','Lokasi')]
 def nav_item(t,n):
  active=t==page or bool(t and page.startswith(t))
  return f'<a href="{e(rel(page,t))}"'+(' aria-current="page"' if active else '')+f'>{e(n)}</a>'
 foot1=''.join(f'<li>{link(page,t,n)}</li>' for t,n in nav[1:])
 foot2=''.join(f'<li>{link(page,"wilayah/"+k+"/",d["short"])}</li>' for k,d in cities.items())
 foot3=''.join(f'<li>{link(page,"motor-honda/"+k+"/",d["name"])}</li>' for k,d in models.items())
 return head(page,title,desc,og_alt,sch)+f'''<body><a class="skip" href="#main">Lewati ke konten utama</a><div class="topbar"><div class="container"><span>Dealer: Cemani, Grogol, Sukoharjo · Senin–Minggu 08.00–17.00 WIB</span><span><a href="{e(wa(page,context))}" rel="noopener noreferrer" target="_blank">WhatsApp Mas Yusuf: 0813-9354-7004</a></span></div></div><header class="site-header"><div class="container header-in"><a class="brand" href="{e(rel(page,''))}"><span class="brandmark" aria-hidden="true">MY</span><span>MAS YUSUF<small>SALES MOTOR HONDA SOLORAYA</small></span></a><button class="menu-toggle" type="button" aria-controls="primary-nav" aria-expanded="false" aria-label="Buka menu navigasi"><span class="menu-icon" aria-hidden="true"><span></span><span></span><span></span></span></button><nav class="nav" id="primary-nav" aria-label="Navigasi utama">{"".join(nav_item(t,n) for t,n in nav)}{cta(page,context,"Chat WhatsApp","small")}</nav></div></header><main id="main">{body}</main><footer class="footer"><div class="container"><div class="footer-grid"><div><strong>Mas Yusuf · Sales Motor Honda Soloraya</strong><p>{e(ADDRESS)}</p><p>Senin–Minggu: 08.00–17.00 WIB<br>WhatsApp: <a href="{e(wa(page,context))}" rel="noopener noreferrer" target="_blank">081393547004</a> (pesan 24 jam; respons sesuai ketersediaan).</p>{cta(page,context,"Konsultasi","small green")}</div><div><strong>Layanan</strong><ul>{foot1}</ul></div><div><strong>Wilayah layanan</strong><ul>{foot2}</ul></div><div><strong>Motor Honda</strong><ul>{foot3}</ul></div></div><p class="footnote">© 2026 Sales Motor Honda Soloraya — Mas Yusuf. Website informasi sales, bukan situs resmi PT Astra Honda Motor. Harga, promo, stok, persyaratan dan persetujuan pembiayaan perlu dikonfirmasi. Website design by <a href="https://trimarzuki.my.id/" target="_blank" rel="noopener">Trimarzuki.my.id</a> — <a href="https://juki.eu.org/" target="_blank" rel="noopener">juki.eu.org</a> — WA developer: <a href="https://wa.me/{DEV}?text=Halo%20Mas%20Juki" target="_blank" rel="noopener">082213028718</a>.</p></div></footer><a class="floatwa" href="{e(wa(page,context))}" target="_blank" rel="noopener noreferrer" aria-label="Chat WhatsApp Mas Yusuf">✆ WhatsApp Mas Yusuf</a></body></html>'''
def description(data,kind):
 if kind=='city':return f'Konsultasi motor Honda baru di {data["short"]}: pilih BeAT, Scoopy, Vario atau PCX, tanya harga OTR, cash dan kredit. Hubungi Mas Yusuf di 081393547004.'
 if kind=='product':return f'Kenali {data["name"]} di Soloraya: info tipe, spesifikasi, harga OTR, cash dan kredit. Konfirmasi unit dan penawaran terbaru via Mas Yusuf 081393547004.'
 return {
 'Motor Honda Soloraya':'Jual motor Honda baru untuk Solo, Klaten, Sragen, Karanganyar, Sukoharjo, Wonogiri dan Boyolali. Cash atau kredit, hubungi Mas Yusuf 081393547004.',
 'Area Layanan':'Layanan konsultasi penjualan motor Honda di Solo, Klaten, Sragen, Karanganyar, Sukoharjo, Wonogiri dan Boyolali. Dealer di Cemani Grogol, Sukoharjo.',
 'Katalog Motor Honda':'Katalog informasi motor Honda BeAT, Scoopy, Vario 125, Vario Evo 160, PCX160, Supra X 125 dan CBR150R. Tanya harga cash atau kredit kepada Mas Yusuf.',
 'Pembelian Cash':'Panduan membeli motor Honda cash di Solo Raya. Cek model, harga OTR, ketersediaan, prosedur pembayaran dan serah terima bersama Mas Yusuf 081393547004.',
 'Kredit Motor Honda':'Konsultasi kredit motor Honda di Solo Raya. Tanyakan DP, cicilan, tenor, syarat dan biaya sesuai model serta domisili. Chat Mas Yusuf 081393547004.',
 'Lokasi Dealer':'Alamat dealer Honda Cemani Grogol, Jl. Sidomukti No.69, Sukoharjo 57552. Buka Senin–Minggu 08.00–17.00 WIB. Hubungi Mas Yusuf 081393547004.'}[data['name']]
seo=[]
def emit(page,kind,data,depth):
 if kind=='city':
  og_alt=f'Informasi motor Honda baru di {data["short"]} — cash dan kredit Mas Yusuf'
 elif kind=='product':
  og_alt=f'Foto referensi {data["name"]} — harga OTR, cash dan kredit di Soloraya'
 elif not page:
  og_alt='Sales Motor Honda Soloraya — Mas Yusuf, cash dan kredit'
 else:
  og_alt={'wilayah/':'Area penjualan motor Honda Soloraya — 7 wilayah layanan','motor-honda/':'Katalog motor Honda untuk Solo Raya — 7 model','pembelian-cash/':'Panduan pembelian motor Honda cash di Soloraya','kredit-motor-honda/':'Konsultasi kredit motor Honda Soloraya — DP dan cicilan','lokasi-dealer/':'Lokasi dealer Honda Cemani, Grogol, Sukoharjo'}[page]
 if kind=='city':
  title=f'Motor Honda {data["short"]} | Cash & Kredit Mas Yusuf';h1=f'Motor Honda {data["name"]} — Cash & Kredit'
  if data['short']=='Sukoharjo':h1='Dealer Motor Honda Sukoharjo — Cemani, Grogol'
  context=f'saya dari {data["short"]}, ingin konsultasi motor Honda baru. Mohon info tipe, harga OTR, stok, dan opsi cash/kredit.'
 elif kind=='product':
  title=f'{data["name"]} Soloraya | Harga OTR, Cash & Kredit';h1=f'{data["name"]} di Soloraya — Cash & Kredit'
  context=f'saya tertarik {data["name"]}. Domisili saya: … Mohon informasi tipe, harga OTR, ketersediaan, dan opsi cash/kredit.'
 else:
  title=data['title'];h1={'':'Motor Honda Baru di Soloraya, Cash atau Kredit','wilayah/':'Area Penjualan Motor Honda Soloraya','motor-honda/':'Katalog Motor Honda untuk Solo Raya','pembelian-cash/':'Beli Motor Honda Cash di Soloraya','kredit-motor-honda/':'Kredit Motor Honda Soloraya — Tanya DP & Cicilan','lokasi-dealer/':'Alamat Dealer Honda Cemani, Grogol, Sukoharjo'}[page]
  context={'':'saya ingin konsultasi pembelian motor Honda baru di Soloraya. Mohon informasi harga, stok, dan metode pembayaran.','wilayah/':'saya ingin tanya layanan penjualan motor Honda untuk domisili saya: …','motor-honda/':'saya ingin membandingkan beberapa model Honda. Mohon informasi tipe dan ketersediaan.','pembelian-cash/':'saya ingin membeli motor Honda cash. Mohon harga OTR sesuai tipe dan domisili saya.','kredit-motor-honda/':'saya ingin konsultasi kredit motor Honda. Tipe: … Domisili: … Kisaran DP: … Tenor: …','lokasi-dealer/':'saya ingin berkunjung ke dealer Cemani. Mohon konfirmasi jadwal dan unit yang bisa diperiksa.'}[page]
 desc=description(data,kind);bc=breadcrumbs(page,kind,data['name'])
 body=hero(page,kind,data,h1,context,bc)
 if not page:
  body+=statusstrip()
  body+=cards('Pilih motor Honda yang sesuai','Tujuh model rujukan, dengan penjelasan tipe dan pertimbangan sebelum membeli. Stok dan harga dikonfirmasi kepada sales.',''.join(card_model(page,k) for k in models),four=True)
  body+=cards('Layanan untuk seluruh Soloraya','Pilih wilayah domisili untuk membaca kebutuhan pembelian lokal. Dealer fisik tetap satu: Cemani, Grogol, Sukoharjo.',''.join(card_city(page,k) for k in cities),soft=True)
 elif page=='motor-honda/':
  body+=cards('Jelajahi pilihan model','Kategori matic, bebek dan sport dengan detail masing-masing.',''.join(card_model(page,k) for k in models),four=True)
 elif page=='wilayah/':
  body+=cards('Pilih wilayah Anda','Setiap halaman memberi panduan pembelian dan konsultasi sesuai kebutuhan daerah.',''.join(card_city(page,k) for k in cities),soft=True)
 elif page=='lokasi-dealer/':body+=mapbox(page)
 body+=article_content(page,data,depth,kind,context)
 if kind=='city':
  body+=cards('Model yang bisa Anda tanyakan di '+data['short'],'Produk referensi yang berkaitan dengan pertimbangan pembeli di halaman ini.',''.join(card_model(page,k) for k in data['recs']),True,True)
  body+=f'<section class="section"><div class="container"><h2>Area layanan lainnya</h2><div class="links-area">{chip(page,"wilayah/","Semua wilayah")}'+''.join(chip(page,'wilayah/'+k+'/',d['short']) for k,d in cities.items() if k!=page.strip('/').split('/')[-1])+'</div></div></section>'
 elif kind=='product':
  body+=cards('Bandingkan model Honda lain','Perbandingan langsung melalui halaman detail model terkait.',''.join(card_model(page,k) for k in data['compare']),True)
  body+=f'<section class="section"><div class="container"><h2>Konsultasi produk sesuai wilayah</h2><div class="links-area">'+''.join(chip(page,'wilayah/'+k+'/',cities[k]['short']) for k in data['areas'])+chip(page,'wilayah/','Semua area')+'</div></div></section>'
 elif not page:body+=mapbox(page)
 elif page in ['pembelian-cash/','kredit-motor-honda/']:
  body+=cards('Tentukan model untuk penawaran','Pilih model sebelum meminta penawaran cash atau simulasi kredit.',''.join(card_model(page,k) for k in ['beat','scoopy','vario-125','pcx']),True,True)
 body+=banner(page,context)
 sch=schema(page,kind,data,title,desc,bc)
 file=ROOT/page/'index.html';file.parent.mkdir(parents=True,exist_ok=True);file.write_text(wrap(page,title,desc,og_alt,sch,body,context),encoding='utf-8')
 types='; '.join(' / '.join(x['@type']) if isinstance(x['@type'],list) else x['@type'] for x in sch['@graph'])
 seo.append({'url':'/'+page,'silo':'Wilayah' if kind=='city' else 'Produk' if kind=='product' else 'Hub / Layanan','primary_keyword':data['primary'],'semantic_keywords':data['keywords'],'intent':'Commercial / Transactional' if page!='motor-honda/' else 'Commercial investigation','meta_title':title,'meta_description':desc,'h1':h1,'schema':types})
for k,d in hubs.items():emit(k+'/' if k else '', 'hub',d,hub_depth[k])
for k,d in cities.items():emit('wilayah/'+k+'/', 'city',d,city_depth[k])
for k,d in models.items():emit('motor-honda/'+k+'/', 'product',d,model_depth[k])
with (ROOT/'seo/page-keyword-map.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=seo[0].keys());w.writeheader();w.writerows(seo)
(ROOT/'404.html').write_text('''<!doctype html><html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Halaman tidak ditemukan | Mas Yusuf</title><meta name="robots" content="noindex">'''+GTM_HEAD+'''<style>body{font:16px/1.6 system-ui;max-width:650px;margin:12vh auto;padding:20px;color:#222}a{color:#b10d20;font-weight:bold}</style></head><body><h1>Halaman tidak ditemukan</h1><p>Silakan kembali ke beranda untuk melanjutkan pencarian motor Honda atau hubungi Mas Yusuf.</p><a id="home" href="./">Kembali ke beranda</a> · <a href="https://wa.me/6281393547004?text=Halo%20mas%20Juki%20Yusuf%2C%20saya%20ingin%20tanya%20motor%20Honda." rel="noopener noreferrer">WhatsApp Mas Yusuf</a></body></html>''',encoding='utf-8')
(ROOT/'.nojekyll').write_text('')
lines=['# Sales Motor Honda Soloraya — Mas Yusuf','','> Website informasi dan konsultasi penjualan motor Honda baru cash dan kredit untuk Solo, Klaten, Sragen, Karanganyar, Sukoharjo, Wonogiri, dan Boyolali. Dealer fisik di Cemani, Grogol, Sukoharjo.','',f'Terakhir diperbarui: {UPDATED_TEXT} ({UPDATED_ISO}).','','Kontak: WhatsApp 0813-9354-7004 (https://wa.me/6281393547004). Showroom: Jl. Sidomukti No.69, Cemani, Kec. Grogol, Kabupaten Sukoharjo, Jawa Tengah 57552. Senin–Minggu 08.00–17.00 WIB.','','## Halaman','']
for row in seo:
 relurl='.' if row['url']=='/' else row['url'].lstrip('/')
 lines.append(f'- [{row["meta_title"]}]({relurl}): {row["meta_description"]}')
lines+=['','## Catatan','','- Harga OTR, DP, cicilan, promo, stok, dan persetujuan kredit wajib dikonfirmasi melalui WhatsApp; tidak ada harga atau klaim promo yang difiktifkan.','- Foto produk adalah foto referensi, bukan stok aktual. Website ini bukan situs resmi PT Astra Honda Motor.','']
(ROOT/'llms.txt').write_text('\n'.join(lines),encoding='utf-8')
print('Generated',len(seo),'index pages')
