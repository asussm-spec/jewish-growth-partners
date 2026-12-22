import re, html, json
import os
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = '/Users/arisussman/knowledge/deliverables/drafts/2026-12-20_deliverable_ari-sussman_personal-website-content.md'
OUT = os.path.join(HERE, '..', 'index.html')

text = open(SRC).read().split('---', 2)[2]
tabs = []
for m in re.finditer(r'<!-- tab: (.+?) -->\n(.*?)(?=\n<!-- tab: |\Z)', text, re.S):
    title = m.group(1)
    parent = None
    pm = re.match(r'(.+) \(under (.+)\)$', title)
    if pm:
        title, parent = pm.group(1), pm.group(2)
    tabs.append({'tab': title, 'parent': parent, 'body': m.group(2).strip()})

LINKS = {
 "Making AI Useful: A Place Jewish Organizations Could Start": "https://arisussman.substack.com/p/making-ai-useful-a-place-jewish-organizations",
 "Fueling the Funnel: How Jewish Organizations Can Surface New Prospects": "https://arisussman.substack.com/p/fueling-the-funnel-how-jewish-organizations",
 "Breaking the negative scale cycle of Jewish institutions": "https://arisussman.substack.com/p/breaking-the-negative-scale-cycle",
 "On growing Jewish Day Schools": "https://arisussman.substack.com/p/on-growing-jewish-day-schools",
 "From Insight to Action: A Case Study in Synagogue Engagement": "https://arisussman.substack.com/p/from-insight-to-action-a-case-study",
 "The Jewish leader as cultural anthropologist": "https://arisussman.substack.com/p/the-jewish-leader-as-cultural-anthropologist",
 "The Lauder Impact Initiative's approach to day school growth": "https://prizmah.app.box.com/s/1d4eunp6dn5mngenjbvkawnbax4f6mac",
 "Building toward systemic collaboration among day schools": "https://prizmah.app.box.com/s/1d4eunp6dn5mngenjbvkawnbax4f6mac",
}

def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:48]

def inline(t):
    t = re.sub(r'\s*\[confirm:[^\]]*\]', '', t)
    e = html.escape(t, quote=False)
    for k, u in LINKS.items():
        ek = html.escape(k, quote=False)
        if e.startswith(ek + '.'):
            return f'<b><a href="{u}">{ek}</a>.</b>' + e[len(ek) + 1:]
    m = re.match(r"^([^.:]{3,70}[.:]) (.+)$", e)
    return e, m

def para(t, bullet):
    t = re.sub(r'\s*\[confirm:[^\]]*\]', '', t).strip()
    if not t:
        return ''
    e = html.escape(t, quote=False)
    for k, u in LINKS.items():
        ek = html.escape(k, quote=False)
        if e.startswith(ek + '.'):
            return f'<b><a href="{u}">{ek}</a>.</b>' + e[len(ek) + 1:]
    if bullet or e.startswith("Who it&#x27;s for.") or e.startswith("Who it's for."):
        m = re.match(r"^([A-Z][^.]{2,80}\.) (.+)$", e)
        if m and len(m.group(1).split()) <= 12:
            return f'<b>{m.group(1)}</b> {m.group(2)}'
    return e

def body_html(body, skip_h1=True):
    out, items = [], []
    def flush():
        if items:
            out.append('<ul>' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>')
            items.clear()
    for blk in body.split('\n\n'):
        blk = blk.strip()
        if not blk:
            continue
        if blk.startswith('- '):
            p = para(blk[2:], True)
            if p: items.append(p)
            continue
        flush()
        if blk.startswith('### '):
            out.append(f'<h3>{html.escape(blk[4:])}</h3>')
        elif blk.startswith('## '):
            out.append(f'<h2>{html.escape(blk[3:])}</h2>')
        elif blk.startswith('# '):
            if not skip_h1:
                out.append(f'<h1>{html.escape(blk[2:])}</h1>')
        else:
            p = para(blk, False)
            if p:
                cls = ' class="lede"' if p.startswith('<b>Who it') else ''
                out.append(f'<p{cls}>{p}</p>')
    flush()
    return '\n'.join(out)

def h1(body):
    m = re.search(r'^# (.+)$', body, re.M)
    return m.group(1) if m else ''

by = {t['tab']: t for t in tabs}
work = [t for t in tabs if t['parent'] == "Work I'm interested in"]
cases = [t for t in tabs if t['parent'] == 'Case studies']

# short descriptions from the index bullets
def index_desc(tabname):
    d = {}
    for line in by[tabname]['body'].split('\n'):
        if line.startswith('- '):
            m = re.match(r'- ([^.]+)\. (.+)', line)
            if m: d[m.group(1)] = m.group(2)
    return d
wdesc = index_desc("Work I'm interested in")
cdesc = index_desc('Case studies')

pages = {}
def page(id, title, inner, crumbs=None, wide=False):
    c = ''
    if crumbs:
        c = f'<p class="crumb"><a href="#{crumbs[0]}">{html.escape(crumbs[1])}</a></p>'
    pages[id] = f'<section class="view" id="v-{id}" data-title="{html.escape(title)}" hidden><div class="wrap {"" if wide else "narrow"}">{c}<h1>{html.escape(title)}</h1>{inner}</div></section>'

# How I work
hw = by['How I work']
page('how-i-work', 'How I work', body_html(hw['body']))

# Work index + pages, with case-study cross links
LABEL = {
 'taking-action-on-data': 'Acting on data',
 'helping-spread-ai-across-an-ecosystem': 'Spreading AI',
 'leveraging-shared-data': 'Shared data',
 'embedded-operator': 'Hands-on operator',
 'benefits-of-systemic-collaboration': 'Systemic collaboration',
 'day-school-funder-advising': 'Day school funders',
}
REL = {  # interest -> case studies
 'taking-action-on-data': ['an-ai-enabled-admissions-crm', 'growing-enrollment-at-a-day-school'],
 'helping-spread-ai-across-an-ecosystem': ['an-ai-enabled-admissions-crm'],
 'leveraging-shared-data': [],
 'embedded-operator': ['growing-enrollment-at-a-day-school', 'helping-a-board-through-hard-choices', 'before-building-consumer-products'],
 'benefits-of-systemic-collaboration': ['facilitating-merger-conversations'],
 'day-school-funder-advising': ['growing-enrollment-at-a-day-school', 'helping-a-board-through-hard-choices', 'facilitating-merger-conversations'],
}
POST = {
 'taking-action-on-data': "Making AI Useful: A Place Jewish Organizations Could Start",
 'helping-spread-ai-across-an-ecosystem': "Making AI Useful: A Place Jewish Organizations Could Start",
 'leveraging-shared-data': "Fueling the Funnel: How Jewish Organizations Can Surface New Prospects",
 'benefits-of-systemic-collaboration': "Breaking the negative scale cycle of Jewish institutions",
 'day-school-funder-advising': "On growing Jewish Day Schools",
}
ctitle = {slug(t['tab']): h1(t['body']) for t in cases}
cshort = dict(zip([slug(t['tab']) for t in cases], list(cdesc.values())))
wtitle = {slug(t['tab']): h1(t['body']) for t in work}
def chips(ids):
    return '<div class="chips">' + ''.join(f'<a class="chip" href="#{i}">{html.escape(LABEL[i])}</a>' for i in ids) + '</div>'
EXT = {  # interest -> case studies that live outside the site
 'leveraging-shared-data': [("Use cases for Jewish engagement data",
   "How specific uses for engagement data, at central organizations and at the institutions themselves, make the case for collecting and analyzing it together.",
   "https://arisussman.substack.com/p/use-cases-for-jewish-engagement-data")],
}
def mini(cid):
    return f'<a class="card" href="#{cid}"><h3>{html.escape(ctitle[cid])}</h3><p>{html.escape(cshort[cid])}</p><span class="more">Read the case study</span></a>'

ICON = {
 'taking-action-on-data': '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
 'helping-spread-ai-across-an-ecosystem': '<circle cx="12" cy="12" r="2.5"/><circle cx="4" cy="5" r="1.8"/><circle cx="20" cy="5" r="1.8"/><circle cx="4" cy="19" r="1.8"/><circle cx="20" cy="19" r="1.8"/><path d="M10 10.3 5.4 6.3M14 10.3l4.6-4M10 13.7l-4.6 4M14 13.7l4.6 4"/>',
 'leveraging-shared-data': '<circle cx="9" cy="12" r="6"/><circle cx="15" cy="12" r="6"/>',
 'embedded-operator': '<path d="M14.5 5.5a4 4 0 0 0 4.9 5.2l-8.6 8.6a2.1 2.1 0 0 1-3-3l8.6-8.6a4 4 0 0 0-1.9-2.2z"/>',
 'benefits-of-systemic-collaboration': '<path d="M4 6h5l3 6 3-6h5M12 12v8"/>',
 'day-school-funder-advising': '<path d="M3 10 12 4l9 6M5 10v9h14v-9M10 19v-5h4v5"/>',
}
SHORT = {
 'taking-action-on-data': ('Taking action on data', 'Helping an organization act on the data it already has, with AI as the enabler.'),
 'helping-spread-ai-across-an-ecosystem': ('Spreading AI across an ecosystem', 'Making AI stick inside organizations and across the funders around them.'),
 'leveraging-shared-data': ('Leveraging shared data', 'Building the communal data no single organization can build alone.'),
 'embedded-operator': ('Embedded operator', 'Hands-on senior help that bridges skill gaps and builds new capabilities.'),
 'benefits-of-systemic-collaboration': ('Understanding the benefits of systemic collaboration', 'Making the case for shared services and mergers concrete.'),
 'day-school-funder-advising': ('Day school funder advising', 'Helping funders invest in day schools beyond affordability.'),
}
def row(pid):
    t, d = SHORT[pid]
    return f'<a class="item" href="#{pid}"><svg viewBox="0 0 24 24" aria-hidden="true">{ICON[pid]}</svg><span><b>{html.escape(t)}</b><span>{html.escape(d)}</span></span></a>'
wcards = []
for t, short in zip(work, list(wdesc.values())):
    pid = slug(t['tab'])
    title = h1(t['body'])
    wcards.append(row(pid))
    rel = ''
    cards = ''.join(mini(c) for c in REL[pid]) + ''.join(
        f'<a class="card" href="{u}"><h3>{html.escape(ti)}</h3><p>{html.escape(d)}</p><span class="more">Read on Substack</span></a>'
        for ti, d, u in EXT.get(pid, []))
    if cards:
        rel += f'<h2>Relevant case studies</h2><div class="grid">{cards}</div>'
    if pid in POST:
        k = POST[pid]
        rel += f'<h2>Related writing</h2><p><a class="postlink" href="{LINKS[k]}">{html.escape(k)}</a></p>'
    page(pid, title, body_html(t['body']) + f'<div class="related">{rel}</div>', ('work', 'Interests'))
wintro = re.search(r"^I don't think.*$", by["Work I'm interested in"]['body'], re.M).group(0)
intro2 = "These are the kinds of work I'd like to do more of. Each page describes the problem as I see it, what I'd do, who it's for, and why I think I'm a good fit."
page('work', "Work I'm interested in", f'<p class="intro">{html.escape(intro2)}</p><div class="items">{"".join(wcards)}</div>', wide=True)

# Case studies
ccards = []
for t, short in zip(cases, list(cdesc.values())):
    pid = slug(t['tab'])
    title = h1(t['body'])
    ccards.append(f'<a class="card" href="#{pid}"><h3>{html.escape(title)}</h3><p>{html.escape(short)}</p><span class="more">Read the case study</span></a>')
    page(pid, title, body_html(t['body']), ('case-studies', 'Case studies'))
cintro = by['Case studies']['body'].split('\n\n')[1]
page('case-studies', 'Case studies', f'<p class="intro">{html.escape(cintro)}</p><div class="grid">{"".join(ccards)}</div>', wide=True)

# Writing
page('writing', 'Writing and talks', body_html(by['Writing and talks']['body']))

# About
# The Doc still has an open [confirm: ...] at the end of this sentence; read cleanly until Ari fills it in.
about = body_html(re.sub(r'cycles most days, plays music, and \[confirm:[^\]]*\]\.?', 'cycles most days and plays music.', by['About']['body']))
page('about', 'About Ari', f'<div class="about"><img class="photo" src="ari.jpg" alt="Ari Sussman"><div>{about}</div></div>', wide=True)

# Home
home_paras = [b for b in by['Home']['body'].split('\n\n') if b.startswith('The son of') or b.startswith("I'm now figuring")]
home_paras = [p.replace(' This site is a way of laying out what I\'m good at, the kinds of work I\'m drawn to, and some examples of what that has looked like so far.', '') for p in home_paras]
hw_heads = re.findall(r'^## (.+)$', hw['body'], re.M)[:4]
posts = [k for k in list(LINKS)[:3]]
home = f'''
<section class="view" id="v-home" data-title="Home" hidden>
 <div class="hero"><div class="wrap herogrid">
  <div class="herotext">
   <h1 class="big">From 30,000 feet to the ground: helping Jewish organizations grow.</h1>
   <p class="intro">I'm Ari Sussman. Jewish Growth Partners is my independent practice, so when you work with it, you work with me.</p>
   {''.join(f'<p>{html.escape(p)}</p>' for p in home_paras)}
   <div class="btns"><a class="btn" href="#contact">Email Ari</a><a class="btn ghost" href="#work">See my interests</a></div>
  </div>
  <img class="photo tall" src="ari.jpg" alt="Ari Sussman">
 </div></div>
 <div class="band"><div class="wrap"><h2>Work I'm interested in</h2><div class="items">{"".join(wcards)}</div></div></div>
 <div class="band alt"><div class="wrap"><h2>Selected case studies</h2><div class="grid">{"".join(ccards[:4])}</div><p><a href="#case-studies">All case studies</a></p></div></div>
 <div class="band"><div class="wrap split"><div><h2>How I work</h2><p>A few things that tend to hold, whatever the organization or topic.</p><p><a href="#how-i-work">More on how I work</a></p></div><ol class="points">{"".join(f'<li>{html.escape(h)}</li>' for h in hw_heads)}</ol></div></div>
 <div class="band alt"><div class="wrap"><h2>Recent writing</h2><ul class="posts">{"".join(f'<li><a href="{LINKS[k]}">{html.escape(k)}</a></li>' for k in posts)}</ul><p><a href="#writing">More writing and talks</a></p></div></div>
</section>'''

contact = '''<section class="view" id="v-contact" data-title="Contact" hidden><div class="wrap narrow"><h1>Get in touch</h1>
<p class="intro">The best way to reach me is by email. I'm glad to talk about a specific project, a longer engagement, or just to compare notes on what you're working on.</p>
<p class="intro"><a href="mailto:asussm@gmail.com">asussm@gmail.com</a></p></div></section>'''

NAV = [('how-i-work', 'How I work'), ('work', 'Interests'), ('case-studies', 'Case studies'), ('writing', 'Writing'), ('about', 'About Ari')]
nav = ''.join(f'<a href="#{i}" data-nav="{i}">{l}</a>' for i, l in NAV)
PARENT = {slug(t['tab']): 'work' for t in work}
PARENT.update({slug(t['tab']): 'case-studies' for t in cases})

doc = open(os.path.join(HERE, 'shell.html')).read()
doc = open(os.path.join(HERE, 'shell.html')).read()
views = (home + ''.join(pages.values()) + contact).replace('I describe it under Helping spread AI usage across an ecosystem.', 'I describe it under <a href="#helping-spread-ai-across-an-ecosystem">Helping spread AI usage across an ecosystem</a>.')
doc = doc.replace('%%NAV%%', nav).replace('%%VIEWS%%', views).replace('%%PARENT%%', json.dumps(PARENT))
import os
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w').write(doc)
print(len(doc), 'bytes;', len(pages) + 2, 'views')
