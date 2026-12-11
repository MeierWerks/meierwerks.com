#!/usr/bin/env python3
"""Assemble meierwerks.com from verbatim copy. Every string in COPY traces to a source noted in COPY-SOURCES.md."""
import html, pathlib, hashlib, re
ROOT = pathlib.Path(__file__).parent; SITE = ROOT/"site"
LIVE = pathlib.Path("/Users/meierwerksinc./Desktop/MeierWerks/business/website/_incoming-2026-09-14/live-site-text")

DIVISIONS = [  # name, slug, colour, one-line descriptor (Brand Architecture sheet, Aug 2026), current products
 ("MW Deep-Learning","deeplearning","#80843E","AI-enabled products and intelligent systems.",["metagraph"]),
 ("MW Composites","composites","#9D8974","Advanced composite materials and systems.",[]),
 ("MW Magnetics","magnetics","#9D3F2C","Magnetic technologies and applications.",[]),
 ("MW Additive","additive","#145868","Additive design and manufacturing.",[]),
 ("MW Heavy","heavy","#D38912","Engineering for demanding physical applications.",[]),
 ("MW Acoustics","acoustics","#0F492B","Audio products, systems and design tools.",["neo-one","sds"]),
]
DIVISION_SITES = {
 "deeplearning":"https://www.mwdeeplearning.com/",
 "composites":"https://www.mwcomposites.com/",
 "magnetics":"https://www.mwmagnetics.com/",
 "additive":"https://www.mwadditive.com/",
 "heavy":"https://www.mw-heavy.com/",
 "acoustics":"https://mwacoustic.com",
}
PRODUCT_URLS = {"neo-one":"https://mwacoustic.com/products.html#neo-one","sds":"https://mwacoustic.com/software.html"}  # Bennett 2026-09-15: product names click through to the product on the division site  # Bennett 2026-09-14: a division with a live site is clickable through to it
PRODUCTS = {  # Brand Architecture sheet + Brand Guide p.11
 "neo-one": dict(name="NEO • ONE", tag="Premier floor-standing speaker", mark="neo-one-mark.svg", pow=False,
   blurb="A floor-standing speaker of exceptional quality and beauty, created through an agnostic approach to design and engineering—drawing from traditional analogue craft and advanced digital technologies wherever each best serves the sound. The result is outstanding acoustics, distinctive beauty and a singularly expressive listening experience."),
 "sds": dict(name="SDS : Speaker Design Suite", tag="Design your sound. See every decision.", mark="sds-mark.svg", pow=True,
   blurb="SDS turns speaker building into a guided, interactive experience. Explore components and configurations—and see, in real time, how every choice affects cost, performance and the finished result."),
 "metagraph": dict(name="MetaGraph", tag="Coordinate your desktop and all of your AI in one system", mark="mg-mark.svg", pow=True,
   blurb="Connect, clarify and harness your AI tools, apps, information, data and correspondence in one engineered, adaptable and highly usable system."),
}
# Live meierwerks.com/divisions copy, verbatim (headline, paragraphs)
LIVE_DIV = {
 "acoustics": ("A Fresh Take on Audio", ["MW Acoustics develops next generation, hardware and software, including: FOCuS™, innovative horn designs, automated dispersion profile generation through: SONIFoRM™, Automated additive infill profiles optimized for frequency and load FoAM™, and AI-Optimized manufacturing: BRiDG™ that push the boundaries of what’s possible in Audio. All of our technologies, including, ISo–TL™, and THNSeT™ Composites have applications in High End Home Audio, Consumer Electronics, Professional Audio, and beyond."]),
 "magnetics": ("FOCuS™ Hardware & Software.", ["To reduce distortion in our speaker while keeping the source signal purely analog, we had to re-engineer how magnetic motor systems are built. MW-Magnetics develops advanced magnet technologies, including variable field-coil systems, high-energy permanent magnets with novel non linear geometries, leading to precision electromagnetic solutions for industries beyond speakers such as Energy Storage, Transportation, and Industrial Automation."]),
 "composites": ("THNSeT™ composite matrix material for superior performance.", ["A process and formula that delivers greater strength, damping, and cost all while reducing weight, with no compromise in sustainability and scaleability. Ideal for the most demanding applications.","The high-strength, low weight, ultra-low resonance, and sustainable materials required for our speakers had not been invented. We needed to develop our own.","MW-Composites specializes in cutting-edge composite technologies, including high-performance carbon fiber, and thermoset/ thermoplastic matrices. Our innovations extend far beyond Audio, enabling breakthroughs in Aerospace, Automotive and Industrial applications."]),
 "additive": ("Revolutionizing high-performance 3D Printing with our FoAM™ Software.", ["No existing additive processes or materials could deliver the vibration-damping characteristics we needed for our speaker. So, we created it. MW Additive specializes in additive manufacturing Software solutions that combine automated geometries with variable constraints. Our solution works with legacy advanced polymer and metal printing technologies, enabling stronger, lighter, and more precise components for industries including Medical, Aerospace and communications."]),
 "deeplearning": ("AI-driven optimizations for manufacturing and engineering with BRiDG™", ["To improve efficiency and precision in our own processes, we had to develop AI tools and workflows that could design, optimize and scale our innovations. MW Deep-Learning deploys an AI Software hub leveraging LLM agents that can augment existing manufacturing workflows, automate complex engineering challenges, and drive next-generation Industrial Automation all while utilizing legacy digital manufacturing Hardware & Software."]),
 "heavy": ("Industrial Scale Solutions", ["MW-Heavy services Businesses in Energy, Transportation and Infrastructure."]),
}
PRINCIPLES = [  # Brand Guide p.4
 ("Craft is a way of thinking","Material judgment, disciplined execution and respect for how things are made guide every decision."),
 ("Technology must earn its place","Use advanced tools where they improve usefulness, performance, access or understanding—not for novelty."),
 ("Complexity should become clear","Engineering and intelligence should make sophisticated systems easier to use, not harder to understand."),
 ("The system must outlive the moment","Every mark, product and communication belongs to an architecture built to expand without losing itself."),
]
# ---------- Named copy constants (2026-09-17) ----------
# These sentences were already on the pages, written inline in the page f-strings below. They are hoisted into
# constants ONLY so the meta descriptions and Open Graph tags can reuse the SAME approved strings verbatim
# (invariant 1: no new copy). Every one is listed in COPY-SOURCES.md; the rendered pages are unchanged.
POSITIONING = "Where the skill of craft meets the precision of technology."          # Bennett, chat 2026-09-15
STATEMENT = ["MeierWerks creates products and systems by joining analog judgment and material intelligence with skilled workmanship and the most advanced technologies.",
 "Technology is not the identity. It is a tool in service of more thoughtful, useful and beautiful work."]  # Brand Guide p.3
ARCH_H2 = "One ownership brand. Distinct divisions. Products with a clear home."      # Brand Guide p.5
ARCH_RULE = "Every product belongs to one division. Only software carries the WRKS endorsement."  # Brand Guide p.6 rule
TECH_LEAD = "Each division exists because a technology our first product needed did not yet exist. We developed it — and each one reaches far beyond audio."  # Bennett brief, chat 2026-09-15
PARTNERS_LEAD = "The programs, platforms and companies MeierWerks works with."        # Bennett, chat 2026-09-14
MISSION = ["Using a proprietary method of agnostic pursuit, we aim to deliver B2B/B2C technology, engineered for superior performance, scalability, & innovation across hardware, software, and manufacturing.",
 "Our first product is a truly remarkable speaker, blending analog and digital technology in ways that deliver extraordinary warmth with the efficiencies of new thinking, new materials, and new processes."]  # Diane, "Proposal - Mission.docx"
CONTACT_FINE = "Kent, CT USA · info@meierwerks.com · (714) 440-5526"                  # live meierwerks.com/contact + footer
# Technology page (Bennett 2026-09-14: "a technology tab so we can talk about all the different divisions'
# technology, and a little bit more detail"). Every trademark and claim is lifted from the live division copy
# (LIVE_DIV above); the per-technology sentences are that copy re-cut by technology — see COPY-SOURCES.md.
# Photos: Pexels licence (free for commercial use, no attribution required), ids in COPY-SOURCES.md.
TECH = [  # slug, lead, [(technology, what it is)], applications, photo alt  — Technology copy per Bennett, chat 2026-09-15 (see COPY-SOURCES.md)
 ("acoustics","MW Acoustics is where the group’s technology meets the listener — every division’s work, applied to consumer products you can hear.",
  [("Magnet topologies","Each MW Acoustics line is defined by its magnet system — neodymium, ferrite, alnico and field coil. The Neo line launches on proven motors from an established driver manufacturer, with MW Magnetics’ motor research informing the lines that follow."),
   ("Acoustic lens and horn","The acoustic lens and compression horn were redesigned with the group’s finite-element, CFD and deep-learning simulation tools, then cut from solid aluminum on MW Heavy’s CNC machines."),
   ("Nested transmission line","Advanced simulation let us nest two cabinets inside each other: a cylindrical transmission line that outperforms the rectangular and square lines of the competition."),
   ("Additive and composite structures","Cabinet structures generated with MW Additive’s software; carbon-fiber diaphragms and constrained-layer damping from MW Composites."),
   ("Manufacturing","CNC machining, precision assembly and the advanced global manufacturing partners developed through MW Heavy."),
   ("SDS : Speaker Design Suite","Design software, powered by WRKS, that shows in real time how every choice affects cost, performance and the finished result.")],
  "Consumer audio is where the group shows its work: high-end home audio, consumer electronics and professional audio.",
  "Neo One compression horn, close up"),
 ("magnetics","To reduce distortion in our speaker while keeping the source signal purely analog, we had to re-engineer how magnetic motor systems are built.",
  [("FOCuS™ Hardware & Software","MW Magnetics’ motor-system technology: variable field-coil systems and high-energy permanent magnets with novel non-linear geometries."),
   ("Variable field-coil systems","Electromagnet motors whose field can be varied — the basis of the Field Coil line."),
   ("High-energy permanent magnets","Ferrite, alnico and neodymium magnets in novel non-linear geometries, leading to precision electromagnetic solutions.")],
  "Electric motors and actuators for automotive and motorsport, aerospace and defense, energy storage, transportation and industrial automation.",
  "Magnetic field lines rendered around a core"),
 ("composites","The high-strength, low weight, ultra-low resonance, and sustainable materials required for our speakers had not been invented. We needed to develop our own.",
  [("THNSeT™ composite matrix","A process and formula that delivers greater strength, damping, and cost all while reducing weight, with no compromise in sustainability and scaleability."),
   ("High-performance carbon fiber","Cutting-edge carbon-fiber composites for the most demanding applications."),
   ("Thermoset / thermoplastic matrices","Matrix systems engineered for strength, damping and scale.")],
  "Structures for aerospace and defense, automotive and Formula One, marine and industrial applications.",
  "Carbon fiber weave, close up"),
 ("additive","No existing additive processes or materials could deliver the vibration-damping characteristics we needed for our speaker. So, we created it.",
  [("FoAM™ Software","Automated additive infill profiles optimized for frequency and load — geometries generated automatically under variable constraints."),
   ("Sovereign, deployable, secure","Slicing that runs on any hardware — deployable on site, at the edge or in the field, with nothing leaving the customer’s control."),
   ("Legacy-compatible","Works with existing advanced polymer and metal printing technologies, enabling stronger, lighter, and more precise components.")],
  "Medical, aerospace and defense, communications and automotive.",
  "A U.S. Marine holds a freshly 3D-printed part on its build plate"),
 ("deeplearning","To improve efficiency and precision in our own processes, we had to develop AI tools and workflows that could design, optimize and scale our innovations.",
  [("BRiDG™","AI-optimized manufacturing: an AI software hub leveraging LLM agents that augment existing manufacturing workflows and automate complex engineering challenges."),
   ("MetaGraph","Connect, clarify and harness your AI tools, apps, information, data and correspondence in one engineered, adaptable and highly usable system."),
   ("Alignment","Research into AI systems that stay safe, predictable and accountable as they scale."),
   ("Computational storage","Moving computation to where the data lives, cutting the cost and energy of large-scale AI."),
   ("Beyond transformers","Next-generation model architectures outside the transformer paradigm. We are looking to the future to design scalable, cost-effective and safe AI."),
   ("Legacy-compatible","Drives next-generation Industrial Automation while utilizing legacy digital manufacturing Hardware & Software.")],
  "Manufacturing, engineering and industrial automation — and the AI infrastructure behind them.",
  "Abstract rendering of a neural network"),
 ("heavy","Industrial Scale Solutions.",
  [("Industrial engineering","Engineering for demanding physical applications, drawing on the group’s magnetics, composites and additive technologies."),
   ("Precision machining","CNC machining and large-format fabrication — the same techniques that cut MW Acoustics’ aluminum horns and lenses."),
   ("Global manufacturing partners","An advanced, vetted network of manufacturing partners for production at industrial scale.")],
  "Energy, transportation, infrastructure, aerospace and defense.",
  "Molten steel being poured in a mill"),
]
# Technology photo filenames. 2026-09-17: every source image over 150 KB was re-encoded to WebP (cwebp -q 82) and
# the JPEG original moved to assets-src/ at the repo root; the rest are unchanged JPEGs. Extensions therefore differ
# per photo — this map is the single place that says which is which.
TECH_PHOTO = {"acoustics":"acoustics.jpg","magnetics":"magnetics.jpg","composites":"composites.jpg",
 "deeplearning":"deeplearning.jpg","additive":"additive.webp","heavy":"heavy.webp"}
# Partners page (Bennett 2026-09-14). Organisations only, named as they name themselves; no third-party logos —
# official badges (NVIDIA Inception, App Store) go in when Bennett supplies the files. Evidence per row in
# COPY-SOURCES.md; rows marked confirm=True still need Bennett's wording.
PARTNER_LOGOS = {  # official marks (see COPY-SOURCES.md): file, show-name-beside-mark
 "NVIDIA Inception":("partners/nvidia-inception.png",False), "FORGE":("partners/forge.png",False),
 "Connecticut Innovations":("partners/ct-innovations-mark.svg",True), "Apple App Store":("partners/app-store-badge.svg",False)}
def partner_card(n,r,b,u):
    logo,showname=PARTNER_LOGOS.get(n,(None,True))
    if logo and showname: head=f'<div class="plogo-row"><img class="plogo mark" src="assets/logos/{logo}" alt=""><div class="pname-big">{E(n)}</div></div>'
    elif logo: head=f'<img class="plogo" src="assets/logos/{logo}" alt="{E(n)}">'
    else: head=f'<div class="pname-big">{E(n)}</div>'
    return f'<a class="partner" href="{u}" target="_blank" rel="noopener">{head}<div class="prole">{E(r)}</div><p>{E(b)}</p></a>'
PARTNERS = [  # name, role, blurb, url
 ("NVIDIA Inception","Program member",
  "NVIDIA’s global program for AI startups. Membership supports MW Deep-Learning with NVIDIA technology, training and go-to-market resources.",
  "https://www.nvidia.com/en-us/startups/"),
 ("FORGE","Startup community",
  "A nonprofit that connects hardware startups with manufacturers and supply-chain partners across New England. MeierWerks is part of the FORGE startup community.",
  "https://forgeimpact.org"),
 ("Connecticut Innovations","Innovation partner",
  "Connecticut’s strategic venture capital arm and innovation agency, supporting the state’s technology companies — including MeierWerks, a Connecticut-based manufacturer.",
  "https://ctinnovations.com"),
 ("Apple App Store","Published developer",
  "SDS : Speaker Design Suite is published on the App Store for Mac, iPhone and iPad.",
  "https://apps.apple.com/us/app/id6788087317"),
]
TEAM = [  # live meierwerks.com/team, verbatim
 ("Bennett Meier","team-bennett-meier.webp","Bennett Meier is the founder and CEO of MeierWerks, a company redefining acoustics, deep learning, material science and manufacturing. With expertise in business management, manufacturing, and business strategy, Bennett has built MeierWerks into a vertically integrated/ United States based domestic manufacturer, developing class leading solutions in: Acoustics, Deep Learning, Additive Manufacturing, Composites, Magnetics and Heavy Industries. Under his leadership, the company is positioning itself as a global leader in post digital manufacturing and next-generation audio technology."),
 ("Roger Shively","team-roger-shively.jpg","Roger Shively brings nearly 40 years of expertise in acoustical engineering, product development, and advanced simulation. He previously served as Chief Engineer for Harman’s North American and Asian acoustic systems divisions. A Purdue alumnus, Roger was awarded the university’s 2022 Outstanding Alumni Award in Engineering Education. Roger is an active member of AES, ASA, SAE, and IEEE, and has published extensively on transducers, psychoacoustics, and computer modeling. Roger holds several patents and currently serves as Co-Chair of the AES Automotive Audio Technical Committee and Chair of the APDA’s Automotive Audio Education Pillar."),
 ("Diane Meier","team-diane-meier.webp","Diane Meier is a branding expert with a proven track record in corporate direction, market expansion, and high-value brand positioning. As Principal of Meier Advertising, she has guided numerous companies toward growth, investment, and successful exits. Notably, she led the transformation of a disparate group of international factories into Sunworthy, the largest global luxury wall-covering brand, culminating in a $1 billion sale. Diane has advised leading brands across luxury retail, technology, and consumer goods, including Neiman Marcus, Balmain, Condé Nast, Blanc de Chine, and Chopard. Her expertise spans corporate strategy, brand storytelling, and scaling businesses from startup to unicorn status, making her a sought-after consultant for founders, executives, and investors."),
 ("Dr. Maximilian Heres","team-maximilian-heres.jpg","Dr. Maximilian Heres is an accomplished engineer and scientist specializing in advanced manufacturing, additive technologies, and automation. Holding an M.S. in Physics and a Ph.D. in Chemical Engineering from the University of Tennessee, Knoxville, he conducted doctoral research at Oak Ridge National Laboratory, focusing on molecular dynamics in polymers. He played a key role in developing the 3D-printed autonomous shuttle, Olli 2.0, at Local Motors, later co-founding Loci Robotics, Inc., where he designed large-format robotic 3D printers. As founder of Heres 3D, he has provided engineering consulting, prototyping, and manufacturing solutions. A hands-on engineer and automotive enthusiast, Maximilian combines expertise in composites, CNC machining, and digital fabrication to push the boundaries of high-tech manufacturing."),
]
NAV = [("Divisions","divisions.html"),("Vision","vision.html"),("Technology","technology.html"),("Partners","partners.html"),("Team","team.html"),("Contact","contact.html")]
E = html.escape

CSS_VER=hashlib.md5((SITE/"assets/styles.css").read_bytes()).hexdigest()[:8]

# ---------- Discoverability layer (2026-09-17) ----------
# Mirrors mwacoustic.com/build.py. Every description and og:description below is an EXISTING approved sentence,
# reused verbatim from the copy constants above (see COPY-SOURCES.md). Invariant 1 holds: nothing new was written.
DOMAIN="meierwerks.com"; SITE_URL=f"https://{DOMAIN}"
# Fill these the day the accounts exist; empty string = tag is not emitted at all.
MEASURE={"ga4":"G-P8QJJJ9JBN", "meta_pixel":"", "gsc_verify":"X8wSHMg5FDX4RILJuQ8vpMscUBvPaBiFMsKlfgads3A", "bing_verify":""}
OG_DEFAULT="assets/img/hero-poster-card.jpg"   # Bennett's own drone still, Kent CT at dusk — the home hero frame

def measurement_head():
    t=[]
    if MEASURE["gsc_verify"]: t.append(f'<meta name="google-site-verification" content="{E(MEASURE["gsc_verify"])}">')
    if MEASURE["bing_verify"]: t.append(f'<meta name="msvalidate.01" content="{E(MEASURE["bing_verify"])}">')
    return "".join(t)

def measurement_body():
    """GA4 + Meta Pixel, plus one shared outbound event so the Partners page App Store click is countable on both."""
    out=[]
    if MEASURE["ga4"]:
        g=E(MEASURE["ga4"])
        out.append(f'<script async src="https://www.googletagmanager.com/gtag/js?id={g}"></script>'
                   f'<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}'
                   f'gtag("js",new Date());gtag("config","{g}");</script>')
    if MEASURE["meta_pixel"]:
        p=E(MEASURE["meta_pixel"])
        out.append('<script>!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?'
                   'n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;'
                   'n.version="2.0";n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];'
                   's.parentNode.insertBefore(t,s)}(window,document,"script","https://connect.facebook.net/en_US/fbevents.js");'
                   f'fbq("init","{p}");fbq("track","PageView");</script>'
                   f'<noscript><img height="1" width="1" style="display:none" alt="" '
                   f'src="https://www.facebook.com/tr?id={p}&ev=PageView&noscript=1"></noscript>')
    if MEASURE["ga4"] or MEASURE["meta_pixel"]:
        out.append('<script>document.addEventListener("click",function(e){var a=e.target.closest'
                   '(\'a[href*="apps.apple.com"]\');if(!a)return;'
                   'if(window.gtag)gtag("event","app_store_click",{link_url:a.href,page:location.pathname});'
                   'if(window.fbq)fbq("trackCustom","AppStoreClick",{page:location.pathname});},true);</script>')
    return "".join(out)

def jsonld(*blocks):
    import json
    return "".join('<script type="application/ld+json">%s</script>' % json.dumps(b, ensure_ascii=False) for b in blocks if b)

# The six divisions and their one-line descriptors are the Brand Architecture sheet's own names and sentences.
_SUBORGS=[dict([("@type","Organization"),("name",n),("description",d)] + ([("url",DIVISION_SITES[s])] if s in DIVISION_SITES else []))
          for n,s,c,d,p in DIVISIONS]
ORG_LD={"@context":"https://schema.org","@type":"Organization","name":"MeierWerks Inc.",
 "url":f"{SITE_URL}/","logo":f"{SITE_URL}/icon-192.png",   # the circular MW mark
 "email":"info@meierwerks.com","telephone":"+1-714-440-5526",
 "address":{"@type":"PostalAddress","addressLocality":"Kent","addressRegion":"CT","addressCountry":"US"},
 "subOrganization":_SUBORGS}

def clean_urls(html, fn, domain="meierwerks.com"):
    """Extensionless internal links (GitHub Pages serves /x for x.html) + canonical tag."""
    html = re.sub(r'href="index\.html(#[^"]*)?"', lambda m: 'href="/%s"' % (m.group(1) or ""), html)
    html = re.sub(r'href="([a-z0-9-]+)\.html(#[^"]*)?"', lambda m: 'href="/%s%s"' % (m.group(1), m.group(2) or ""), html)
    html = re.sub(r'href="https://(mwacoustic\.com|meierwerks\.com)/([a-z0-9-]+)\.html(#[^"]*)?"', lambda m: 'href="https://%s/%s%s"' % (m.group(1), m.group(2), m.group(3) or ""), html)
    slug = "" if fn == "index.html" else fn[:-5]
    canon = '<link rel="canonical" href="https://%s/%s">' % (domain, slug)
    if 'rel="canonical"' not in html:
        html = re.sub(r'(</title>)', r'\1' + canon, html, count=1)
    return html

def shell(title, body, current=None, desc=f"MeierWerks. {POSITIONING}", og_image=None, ld=None, og_type="website"):
    CUR=' aria-current="page"'
    nav = "".join(f'<li><a href="{h}"{CUR if h==current else ""}>{E(l)}</a></li>' for l,h in NAV)
    img=f"{SITE_URL}/{og_image or OG_DEFAULT}"
    social=(f'<meta property="og:site_name" content="MeierWerks"><meta property="og:type" content="{og_type}">'
            f'<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">'
            f'<meta property="og:image" content="{E(img)}"><meta property="og:locale" content="en_US">'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(title)}">'
            f'<meta name="twitter:description" content="{E(desc)}"><meta name="twitter:image" content="{E(img)}">')
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
{social}{measurement_head()}{jsonld(*(ld or []))}
<link rel="icon" href="favicon.ico" sizes="any"><link rel="icon" href="assets/logos/mw-circle-black.svg" type="image/svg+xml"><link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png"><link rel="icon" type="image/png" sizes="192x192" href="icon-192.png"><link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png"><meta name="theme-color" content="#145868">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@700&family=Jost:ital,wght@0,500;1,500&display=swap">
<link rel="stylesheet" href="assets/styles.css?v={CSS_VER}"></head>
<body>
<header class="site-header"><div class="wrap">
<a class="brand" href="index.html" aria-label="MeierWerks home"><img class="stamp" src="assets/logos/mw-stamp-white.svg" alt=""><img class="wordmark" src="assets/logos/wordmark-white.svg" alt="MeierWerks"></a>
<nav aria-label="Primary"><ul class="nav">{nav}</ul></nav>
</div></header>
<main>{body}</main>
<footer class="site-footer"><div class="wrap">
<img src="assets/logos/mw-stamp+wordmark-white.svg" alt="MeierWerks">
<div><ul>{"".join(f'<li><a href="{h}">{E(l)}</a></li>' for l,h in NAV)}</ul>
<p class="fine">Kent, CT USA &nbsp;·&nbsp; <a href="mailto:info@meierwerks.com">info@meierwerks.com</a> &nbsp;·&nbsp; (714) 440-5526</p></div>
<div class="right">© MeierWerks Inc. All rights reserved.</div>
</div></footer>
{measurement_body()}
</body></html>'''

def division_tile(d):
    name,slug,c,desc,prods = d
    def pname(k):
        n=E(PRODUCTS[k]["name"]); u=PRODUCT_URLS.get(k)
        return f'<a class="plink" href="{u}" target="_blank" rel="noopener">{n}</a>' if u else n
    if prods: p = '<div class="products">Current products: ' + " · ".join(pname(k) for k in prods) + '</div>'
    else: p = ""
    href=DIVISION_SITES.get(slug,f"divisions.html#{slug}"); ext=' target="_blank" rel="noopener"' if slug in DIVISION_SITES else ""
    return f'''<div class="division"><a class="division-link" href="{href}"{ext} aria-label="{E(name)}"></a><img class="tile" src="assets/logos/tile-{slug}.svg" alt="">
<div><div class="name">{E(name)}</div><div class="role">Division</div><p>{E(desc)}</p>{p}</div></div>'''

def product_card(k):
    p = PRODUCTS[k]
    img = f'<img src="assets/logos/{p["mark"]}" alt="">' if p["mark"] else ""
    pow_ = '<div class="pow poweredby"><img class="pb-text" src="assets/logos/powered-by-black.svg" alt="Powered by"><img class="pb-logo" src="assets/logos/wrks-color.svg" alt="WRKS"></div>' if p["pow"] else ""
    inner = f'{img}<div class="pname">{E(p["name"])}</div><div class="ptag">{E(p["tag"])}</div><p>{E(p["blurb"])}</p>{pow_}'
    u = PRODUCT_URLS.get(k)
    return f'<a class="product" href="{u}" target="_blank" rel="noopener">{inner}<div class="pgo">View {E(p["name"])} →</div></a>' if u else f'<div class="product">{inner}</div>'

# ---------- Home ----------
home = f'''
<section class="hero hero-film"><video class="hero-bg" autoplay muted loop playsinline preload="metadata" poster="assets/img/hero-poster.webp" aria-hidden="true" tabindex="-1"><source src="assets/video/evening-mist.mp4" type="video/mp4"></video><div class="hero-scrim" aria-hidden="true"></div><div class="wrap"><p class="eyebrow">Foundation</p>
<div class="grid"><h1>{E(POSITIONING)}</h1>
<div class="statement"><p>{E(STATEMENT[0])}</p><p>{E(STATEMENT[1])}</p></div></div></div></section>
<section class="band-teal"><div class="wrap"><p class="eyebrow">Brand architecture</p>
<h2>{E(ARCH_H2)}</h2>
<p class="lead" style="margin:18px 0 36px">{E(ARCH_RULE)}</p>
<div class="divisions">{"".join(division_tile(d) for d in DIVISIONS)}</div></div></section>
<section><div class="wrap"><p class="eyebrow">Foundation</p><h2>Four governing principles</h2><hr class="rule" style="margin-bottom:36px">
<div class="principles">{"".join(f'<div class="principle"><div class="num">{i:02d}</div><div><h3>{E(t)}</h3><p>{E(b)}</p></div></div>' for i,(t,b) in enumerate(PRINCIPLES,1))}</div></div></section>
<section class="band-black tight"><div class="wrap wrks"><p class="poweredby"><img class="pb-text" src="assets/logos/powered-by-white.svg" alt="Powered by"><img class="pb-logo" src="assets/logos/wrks-color.svg" alt="WRKS"></p><p class="wrks-caption">WRKS is a collection of proprietary physics and simulation engines, built into our software and services.</p></div></section>
'''
# ---------- Divisions ----------
def plain_tiles():
    """tile-{slug}-plain.svg = the delivered tile with its accent band filled in the tile cream (start state of the wipe)"""
    cream='rgb(95.53833%, 93.418884%, 89.089966%)'
    for name,slug,c,desc,prods in DIVISIONS:
        src=(SITE/"assets/logos"/f"tile-{slug}.svg").read_text()
        (SITE/"assets/logos"/f"tile-{slug}-plain.svg").write_text(src.replace(f'fill="{c}"',f'fill="{cream}"',1))
plain_tiles()
divs = []
for name,slug,c,desc,prods in DIVISIONS:
    head, paras = LIVE_DIV[slug]
    prod_html = f'<div class="products-grid">{"".join(product_card(k) for k in prods)}</div>' if prods else ""
    site_link = (
        f'<p class="more"><a href="{DIVISION_SITES[slug]}">Visit MW Deep-Learning</a></p>'
        if slug == "deeplearning" else ""
    )
    divs.append(f'''<div class="div-section" id="{slug}" data-slug="{slug}"><div>
<div class="mark">{'<a href="'+DIVISION_SITES[slug]+'" target="_blank" rel="noopener" aria-label="'+E(name)+' website">' if slug in DIVISION_SITES else ''}<img class="tile big" src="assets/logos/tile-{slug}.svg" alt=""><canvas class="tile big reel-tile" width="264" height="264" data-plain="assets/logos/tile-{slug}-plain.svg" aria-hidden="true"></canvas><img class="divname" src="assets/logos/division-{slug}-black.svg" alt="{E(name)}">{'</a>' if slug in DIVISION_SITES else ''}</div>
</div>
<div><p class="label">Division</p><h2>{E(name)}</h2><p class="head">{E(head)}</p>{"".join(f"<p>{E(x)}</p>" for x in paras)}
{('<p class="label" style="margin-top:26px">Current products</p>' + prod_html) if prods else ""}{site_link}</div></div>''')
divisions = f'''<section class="tight"><div class="wrap"><p class="eyebrow">Brand architecture</p><h1 style="font-size:clamp(40px,5.5vw,76px)">The operating structure</h1><hr class="rule"><p class="lead" style="margin-top:18px">{E(ARCH_RULE)}</p></div></section>
<div class="wrap divs-list">{"".join(divs)}</div>
<script>
(function(){{
  if(window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;          // static SVG tiles stay
  var DPR=Math.min(3,window.devicePixelRatio||1), N=Math.round(132*DPR), FEATHER=0.05, EASE=0.22;
  var tiles=Array.prototype.slice.call(document.querySelectorAll('canvas.reel-tile'));
  function bitmap(img){{ var c=document.createElement('canvas'); c.width=c.height=N; c.getContext('2d').drawImage(img,0,0,N,N); return c; }}   // rasterise each SVG once
  var off=document.createElement('canvas'); off.width=off.height=N; var ox=off.getContext('2d');
  var items=tiles.map(function(cv){{ cv.width=cv.height=N; var img=cv.previousElementSibling; var plain=new Image(); plain.src=cv.dataset.plain;
    return {{cv:cv,ctx:cv.getContext('2d'),color:img,plain:plain,pb:null,cb:null,p:0,target:0,ready:false}}; }});
  function draw(it,p){{ var c=it.ctx; c.clearRect(0,0,N,N); c.drawImage(it.pb,0,0); if(p<=0) return;
    ox.globalCompositeOperation='source-over'; ox.clearRect(0,0,N,N); ox.drawImage(it.cb,0,0);
    if(p<1){{ var g=ox.createLinearGradient(0,N,N,0); var a=Math.max(0,p-FEATHER); g.addColorStop(0,'rgba(0,0,0,1)'); g.addColorStop(a,'rgba(0,0,0,1)'); g.addColorStop(Math.min(1,p),'rgba(0,0,0,0)'); g.addColorStop(1,'rgba(0,0,0,0)');
      ox.globalCompositeOperation='destination-in'; ox.fillStyle=g; ox.fillRect(0,0,N,N); ox.globalCompositeOperation='source-over'; }}
    c.drawImage(off,0,0); }}
  function progress(it){{ var r=it.cv.getBoundingClientRect(), H=window.innerHeight;
    var atBottom=(window.innerHeight+window.scrollY)>=(document.documentElement.scrollHeight-2); if(atBottom) return 1;
    return Math.min(1,Math.max(0,(H-r.bottom)/(H*0.33))); }}           // 0 = mark just fully on screen at the bottom edge; 1 a third of the screen higher
  var raf=null;
  function frame(){{ raf=null; var moving=false;
    items.forEach(function(it){{ if(!it.ready) return; var d=it.target-it.p; if(Math.abs(d)<0.0015){{ if(it.p!==it.target){{ it.p=it.target; draw(it,it.p); }} return; }}
      it.p+=d*EASE; draw(it,it.p); moving=true; }});
    if(moving) raf=requestAnimationFrame(frame); }}
  function retarget(){{ items.forEach(function(it){{ if(it.ready) it.target=progress(it); }}); if(!raf) raf=requestAnimationFrame(frame); }}
  items.forEach(function(it){{ var n=0; function ok(){{ if(++n<2) return; it.pb=bitmap(it.plain); it.cb=bitmap(it.color); it.ready=true; it.p=it.target=progress(it); draw(it,it.p);
      it.cv.classList.add('on'); it.color.classList.add('hidden'); }}
    it.plain.addEventListener('load',ok,{{once:true}}); if(it.color.complete&&it.color.naturalWidth) ok(); else it.color.addEventListener('load',ok,{{once:true}}); }});
  window.addEventListener('scroll',retarget,{{passive:true}}); window.addEventListener('resize',function(){{ retarget(); }});
}})();
</script>'''
# ---------- Principles ----------
principles = f'''<section class="hero" style="padding-bottom:0"><div class="wrap"><p class="eyebrow">Foundation</p>
<div class="grid"><h1>{E(POSITIONING)}</h1>
<div class="statement"><p>{E(STATEMENT[0])}</p><p>{E(STATEMENT[1])}</p></div></div></div></section>
<section><div class="wrap"><h2>Four governing principles</h2><hr class="rule" style="margin-bottom:36px">
<div class="principles">{"".join(f'<div class="principle"><div class="num">{i:02d}</div><div><h3>{E(t)}</h3><p>{E(b)}</p></div></div>' for i,(t,b) in enumerate(PRINCIPLES,1))}</div></div></section>
<section class="band-teal"><div class="wrap"><p class="eyebrow">Mission</p><h2>Mission and proof</h2>
<p class="lead" style="margin-top:22px">{E(MISSION[0])}</p>
<p class="lead">{E(MISSION[1])}</p></div></section>'''
# ---------- Technology ----------
DIV_BY_SLUG = {d[1]: d for d in DIVISIONS}
def tech_section(t):
    slug, lead, items, apps, alt = t
    name = DIV_BY_SLUG[slug][0]
    TECH_LINKS = {"SDS : Speaker Design Suite": PRODUCT_URLS["sds"]}
    def dt(k): u=TECH_LINKS.get(k); return f'<a href="{u}" target="_blank" rel="noopener">{E(k)}</a>' if u else E(k)
    dl = "".join(f'<div><dt>{dt(k)}</dt><dd>{E(v)}</dd></div>' for k,v in items)
    return f'''<section class="tech" id="{slug}">
<figure class="tech-photo"><img src="assets/img/tech/{TECH_PHOTO[slug]}" alt="{E(alt)}" loading="lazy"></figure>
<div class="tech-body"><p class="label">Division</p><h2><img class="divname" src="assets/logos/division-{slug}-black.svg" alt="{E(name)}"></h2>
<p class="head">{E(lead)}</p><dl class="tech-items">{dl}</dl>
<p class="label" style="margin-top:26px">Applications</p><p>{E(apps)}</p>
<p class="more"><a href="divisions.html#{slug}">{E(name)} on the Divisions page →</a></p></div></section>'''
technology = f'''<section class="tight"><div class="wrap"><p class="eyebrow">Technology</p><h1 style="font-size:clamp(40px,5.5vw,76px)">The technology behind each division</h1><hr class="rule"><p class="lead" style="margin-top:18px">{E(TECH_LEAD)}</p></div></section>
<div class="wrap tech-list">{"".join(tech_section(t) for t in TECH)}</div>'''
# ---------- Partners ----------
partners = f'''<section class="tight"><div class="wrap"><p class="eyebrow">Partners</p><h1 style="font-size:clamp(40px,5.5vw,76px)">Partners and programs</h1><hr class="rule"><p class="lead" style="margin-top:18px">{E(PARTNERS_LEAD)}</p></div></section>
<section style="padding-top:0"><div class="wrap"><div class="partners">{"".join(partner_card(n,r,b,u) for n,r,b,u in PARTNERS)}</div></div></section>'''
# ---------- Team ----------
team = f'''<section><div class="wrap"><p class="eyebrow">MeierWerks</p><h1 style="font-size:clamp(40px,5.5vw,76px)">Meet the Team</h1><hr class="rule" style="margin-bottom:40px">
<div class="team">{"".join(f'<div class="member"><div class="portrait"><img src="assets/img/{img}" alt="{E(n)}" loading="lazy"></div><div><h3>{E(n)}</h3><p>{E(b)}</p></div></div>' for n,img,b in TEAM)}</div></div></section>'''
# ---------- Contact ----------
contact = '''<section><div class="wrap"><p class="eyebrow">MeierWerks</p><h1 style="font-size:clamp(40px,5.5vw,76px)">Contact</h1><hr class="rule" style="margin-bottom:40px">
<div class="contact"><dl><dt>Location</dt><dd>Kent, CT USA</dd><dt>Email</dt><dd><a href="mailto:info@meierwerks.com">info@meierwerks.com</a></dd><dt>Phone</dt><dd><a href="tel:+17144405526">(714) 440-5526</a></dd></dl>
<form action="mailto:info@meierwerks.com" method="post" enctype="text/plain">
<label>Name<input id="name" name="name" type="text" autocomplete="name" required></label>
<label>Email<input id="email" name="email" type="email" autocomplete="email" required></label>
<label>Subject<input id="subject" name="subject" type="text"></label>
<label>Message<textarea id="message" name="message" rows="6" required></textarea></label>
<button type="submit">Send</button></form></div></div></section>'''
# Privacy page moved to MW Acoustics (owner of SDS) on 2026-09-14 at Bennett's request.


# ---------- Page-level JSON-LD (2026-09-17) ----------
# Only schema that maps to content already on the page: the six divisions, the four team bios, the partner list and
# the contact details. Every name, descriptor and bio below is the same approved string the page renders.
DIVISIONS_LD={"@context":"https://schema.org","@type":"ItemList","name":"MeierWerks divisions",
 "itemListElement":[{"@type":"ListItem","position":i,"item":o} for i,o in enumerate(_SUBORGS,1)]}
TEAM_LD=[{"@context":"https://schema.org","@type":"Person","name":n,"description":b,
 "image":f"{SITE_URL}/assets/img/{img}","worksFor":{"@type":"Organization","name":"MeierWerks Inc.","url":f"{SITE_URL}/"}}
 for n,img,b in TEAM]
PARTNERS_LD={"@context":"https://schema.org","@type":"ItemList","name":"Partners and programs",
 "itemListElement":[{"@type":"ListItem","position":i,
   "item":{"@type":"Organization","name":n,"description":b,"url":u}} for i,(n,r,b,u) in enumerate(PARTNERS,1)]}
CONTACT_LD={"@context":"https://schema.org","@type":"ContactPage","url":f"{SITE_URL}/contact",
 "description":CONTACT_FINE,"about":{"@type":"Organization","name":"MeierWerks Inc.","url":f"{SITE_URL}/"}}

pages = {  # fn: (title, body, nav-current, description, extra JSON-LD, og image, og type)
 "index.html":("MeierWerks",home,None,STATEMENT[0],[],None,"website"),
 "divisions.html":("Divisions — MeierWerks",divisions,"divisions.html",f"{ARCH_H2} {ARCH_RULE}",[DIVISIONS_LD],None,"website"),
 "technology.html":("Technology — MeierWerks",technology,"technology.html",TECH_LEAD,[],"assets/img/tech/acoustics.jpg","website"),
 "partners.html":("Partners — MeierWerks",partners,"partners.html",PARTNERS_LEAD,[PARTNERS_LD],None,"website"),
 "vision.html":("Vision — MeierWerks",principles,"vision.html",STATEMENT[1],[],None,"website"),
 "team.html":("Team — MeierWerks",team,"team.html",f"MeierWerks. {POSITIONING}",TEAM_LD,None,"website"),
 "contact.html":("Contact — MeierWerks",contact,"contact.html",CONTACT_FINE,[CONTACT_LD],None,"website")}
for fn,(t,b,cur,dsc,ld,ogi,ogt) in pages.items():
    (SITE/fn).write_text(clean_urls(shell(t,b,cur,desc=dsc,og_image=ogi,ld=[ORG_LD]+ld,og_type=ogt), fn)); print("built",fn)
# "Principles" became "Vision" (Bennett 2026-09-14). The old URL was live and linked; keep it answering.
(SITE/"principles.html").write_text('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Vision — MeierWerks</title>'
 '<link rel="canonical" href="https://meierwerks.com/vision"><meta http-equiv="refresh" content="0; url=/vision">'
 '</head><body><p>This page moved to <a href="/vision">Vision</a>.</p></body></html>'); print("built principles.html (redirect)")
# ---------- SDS legal redirects (2026-09-16). The SDS Privacy Policy, Terms and support page belong to MW Acoustics
# (mwacoustic.com), NOT the parent: Bennett does not want MeierWerks entangled in the subsidiary's legal documents.
# These stubs carry NO legal text. They exist only because the approved SDS 0.1.2 app and its App Store listing have
# meierwerks.com/privacy, /terms and /support compiled in, and those installs keep following the old links long after
# a new release ships. Keep them until the old install base has aged out, not for a week. canonical -> MW Acoustics,
# noindex, written outside the pages loop so clean_urls() cannot stamp a self-canonical on them.
for _slug, _title in (("privacy", "Privacy Policy"), ("terms", "Terms of Use"), ("support", "SDS Support")):
    _dest = f"https://mwacoustic.com/{_slug}"
    (SITE/f"{_slug}.html").write_text(
        f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{_title} — MW Acoustics</title>'
        f'<meta name="robots" content="noindex"><link rel="canonical" href="{_dest}">'
        f'<meta http-equiv="refresh" content="0; url={_dest}">'
        f'</head><body><p>This page is at <a href="{_dest}">{_dest}</a>.</p></body></html>')
    print(f"built {_slug}.html (redirect to MW Acoustics)")

# ---------- robots.txt + sitemap.xml (2026-09-17) ----------
# Built from `pages`, so only the seven real pages are listed. The redirect stubs are deliberately absent:
# /principles redirects to /vision, and /privacy, /terms and /support are content-free noindex redirects to
# MW Acoustics. They stay crawlable (so the canonical is read) but must never be offered as pages of this site.
import datetime
_today=datetime.date.today().isoformat()
_PRIORITY={"index.html":"1.0","divisions.html":"0.9","technology.html":"0.9","vision.html":"0.7",
 "partners.html":"0.6","team.html":"0.6","contact.html":"0.6"}
_urls="".join(
 '<url><loc>%s/%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>' %
 (SITE_URL, "" if fn=="index.html" else fn[:-5], _today, _PRIORITY.get(fn,"0.5")) for fn in pages)
(SITE/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
 '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>\n' % _urls)
(SITE/"robots.txt").write_text("User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % SITE_URL)
print("built sitemap.xml + robots.txt")
