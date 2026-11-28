#!/usr/bin/env python3
"""Builds taqnikx.in: every HTML page, sitemap.xml and the SOP template downloads.

    python3 tools/build.py            # pages + sitemap
    python3 tools/build.py --docs     # also the Word and PDF templates (needs python-docx and LibreOffice)

Edit the text in this file, run it, then commit the changed files.
"""
import html
import json
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://taqnikx.in'
CHROME = 'https://chromewebstore.google.com/detail/hjfadmhhfojbecpklcbegigjdndcoofd'
EDGE = 'https://microsoftedge.microsoft.com/addons/detail/kaagaz-banao/jmokbkphgeibebohgmcfngpeonegdkaf'
YT_ID = 'aCBIkvXvmX8'
# Social profiles: add a line here (YouTube, LinkedIn…) and it shows in every footer and on the company home.
SOCIAL = [
    ('Instagram', 'https://www.instagram.com/taqnikx/',
     '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/>'),
    ('YouTube', 'https://www.youtube.com/@TaqnikX', '<rect x="2" y="5" width="20" height="14" rx="4"/><path d="m10 9 5 3-5 3z" fill="currentColor"/>'),
    ('LinkedIn', 'https://www.linkedin.com/company/144117249/', '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10v7M8 7v.01M12 17v-4a2 2 0 0 1 4 0v4M12 10v7"/>'),
]


def social_links(cls='social'):
    return f'<ul class="{cls}">' + ''.join(
        f'<li><a href="{u}" rel="me noopener" target="_blank" aria-label="TaqnikX on {n}"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">{p}</svg><span>{n}</span></a></li>'
        for n, u, p in SOCIAL) + '</ul>'
EMAIL = 'support@taqnikx.in'
KB = '/kaagaz-banao'
KB_HOME, HOWTO, TPL, CMP, KPRIV, DL = (f'{KB}/', f'{KB}/how-to-make-an-sop/', f'{KB}/sop-templates/', f'{KB}/vs-scribe-tango/', f'{KB}/privacy/', f'{KB}/downloads/')
UPDATED = date(2026, 11, 28)
CHECKED = '28 Nov 2026'
e = html.escape

# ---------------------------------------------------------------- templates

TEMPLATES = [
    {
        'slug': 'hr-onboarding', 'cat': 'hr', 'catname': 'HR', 'name': 'HR onboarding',
        'title': 'New employee onboarding', 'code': 'HR-SOP-001', 'dept': 'Human Resources',
        'card': 'Accounts, documents, laptop and first-week checklist.',
        'intro': "A ready SOP for an employee's first day: the HR record, joining documents, accounts, laptop and the first-week check-in.",
        'purpose': 'To set out the steps to onboard a new employee on day one, so that every new joiner gets the same accounts, documents and equipment.',
        'scope': 'All new full-time and contract employees, at every office.',
        'roles': ['HR Executive: carries out the steps.', 'HR Head: approves this SOP.', 'IT: creates accounts and hands over the laptop.'],
        'steps': [
            'Open the HR portal and sign in with your HR account.',
            'Click the <b>Add employee</b> button.',
            'Fill in the <b>Full name</b>, <b>Joining date</b>, <b>Department</b> and <b>Reporting manager</b> fields.',
            'Upload the signed offer letter.',
            'Upload the ID proof and the address proof.',
            'Click the <b>Save</b> button and note the employee ID.',
            'Raise an email and chat account request with IT.',
            'Add the employee to payroll using the bank details from the joining form.',
            'Record the laptop asset tag against the employee ID.',
            'Share the employee handbook and collect the signed acknowledgement.',
            'Schedule the first-week check-in with the reporting manager.',
            'Mark onboarding as complete in the HR portal.',
        ],
        'covers': ['Creating the employee record in the HR portal', 'Collecting and checking joining documents', 'Email, chat and payroll set-up', 'Laptop handover and first-week check-in'],
    },
    {
        'slug': 'government-portal-registration', 'cat': 'government', 'catname': 'Government', 'name': 'Government portal registration',
        'title': 'Register on a government portal', 'code': 'GOV-SOP-004', 'dept': 'Operations',
        'card': 'Registration, OTP and document upload, with ID numbers blurred.',
        'intro': 'A ready SOP for creating a new registration on a government portal: details, OTP, documents and the acknowledgement.',
        'purpose': 'To describe how to create a profile and fill in the registration form on a government portal, so that every filing is done the same way.',
        'scope': 'Staff who file registrations and applications for the company.',
        'roles': ['Operations Executive: carries out the steps.', 'Operations Manager: approves this SOP.'],
        'steps': [
            'Open the portal and click <b>Register</b> or <b>New user</b>.',
            'Select the registration type (individual or business).',
            'Fill in the <b>Name</b> field exactly as it appears on the PAN card.',
            'Fill in the <b>Mobile number</b> and <b>Email</b> fields.',
            'Click the <b>Send OTP</b> button and enter the OTP you receive.',
            "Create a password that meets the portal's rules.",
            'Fill in the address and the PIN code.',
            'Upload the required documents in the allowed format and size.',
            'Enter the captcha and click the <b>Submit</b> button.',
            'Note the application or reference number shown on screen.',
            'Download and save the acknowledgement.',
            'Record the reference number in the company filing register.',
        ],
        'covers': ['Choosing the right registration type', 'OTP and password set-up', 'Uploading documents in the right format', 'Saving the acknowledgement and reference number'],
    },
    {
        'slug': 'customer-refund-request', 'cat': 'support', 'catname': 'Support', 'name': 'Customer refund request',
        'title': 'Handle a refund request', 'code': 'CS-SOP-002', 'dept': 'Customer Support',
        'card': 'Find the order, check eligibility, issue and log the refund.',
        'intro': 'A ready SOP for support agents: check whether an order can be refunded, issue the refund and tell the customer.',
        'purpose': 'To make sure every refund request is checked, issued and logged the same way.',
        'scope': 'Support agents handling refund requests for online orders.',
        'roles': ['Support Agent: carries out the steps.', 'Support Lead: approves this SOP and handles exceptions.'],
        'steps': [
            'Open the order system and search for the order number.',
            'Check the order date against the refund period in the refund policy.',
            'Check the item status: returned, not delivered or damaged.',
            'If the order is not eligible, reply with the <b>Refund not eligible</b> template and stop.',
            'Click the <b>Issue refund</b> button and select the original payment method.',
            'Fill in the <b>Amount</b> and <b>Reason</b> fields.',
            'Click the <b>Confirm refund</b> button.',
            'Copy the refund ID into the support ticket.',
            'Reply to the customer with the refund ID and the expected time.',
        ],
        'covers': ['Checking eligibility against the refund policy', 'Issuing the refund to the original payment method', 'Logging the refund ID in the ticket', 'Replying to the customer'],
    },
    {
        'slug': 'new-laptop-setup', 'cat': 'it', 'catname': 'IT', 'name': 'New laptop setup',
        'title': 'Set up a new laptop', 'code': 'IT-SOP-007', 'dept': 'IT',
        'card': 'Standard apps, email, VPN and security settings.',
        'intro': 'A ready SOP for the IT team: prepare a new laptop with the standard apps, VPN and security settings before handover.',
        'purpose': 'To set up every new laptop with the standard apps, VPN and security settings before it is handed to an employee.',
        'scope': 'IT staff preparing company laptops for employees.',
        'roles': ['IT Executive: carries out the steps.', 'IT Manager: approves this SOP.'],
        'steps': [
            'Record the serial number and asset tag in the asset register.',
            'Sign in with the IT admin account and install all system updates.',
            'Enrol the laptop in the company device management.',
            'Install the standard apps from the approved list.',
            'Set up the company email and chat apps.',
            'Install the VPN app and test the connection.',
            'Turn on disk encryption and save the recovery key in the IT vault.',
            'Turn on antivirus and automatic updates.',
            "Create the employee's user account and sign out of the admin account.",
            'Hand over the laptop and collect the signed asset form.',
        ],
        'covers': ['Asset register entry', 'Updates, device management and standard apps', 'Email, chat and VPN', 'Encryption, antivirus and handover'],
    },
]
for t in TEMPLATES:
    t['url'] = f'{TPL}{t["slug"]}/'
    t['file'] = f'{t["code"].lower()}-{t["slug"]}'
    t['pages'] = 2  # pages in the Word/PDF download (check after changing the steps)

# ---------------------------------------------------------------- page parts

NAV = [(HOWTO, 'How to make an SOP'), (TPL, 'SOP templates'),
       (CMP, 'Compare'), (KPRIV, 'Privacy')]


def head(path, title, desc, extra=''):
    url = SITE + path
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Kaagaz Banao by TaqnikX">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/img/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#fbf8f1" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#15161b" media="(prefers-color-scheme: dark)">
<link rel="icon" href="/assets/img/kaagaz-banao-mark.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Caladea:wght@400;700&amp;family=Inter:wght@400;500;600;700&amp;display=swap">
<link rel="stylesheet" href="/assets/site.css">
{extra}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
'''


def txo(kind='mark', height=None, cls=''):
    """TaqnikX logo that switches to the silver version in dark mode."""
    light, dark, w, h = {
        'mark': ('txo-ink.png', 'txo-silver-mark.png', 654, 198),
        'full': ('txo-ink-full.png', 'txo-silver.png', 654, 252),
    }[kind]
    st = f' style="height:{height}px;width:auto"' if height else ''
    return (f'<picture><source srcset="/assets/img/{dark}" media="(prefers-color-scheme: dark)">'
            f'<img src="/assets/img/{light}" alt="TaqnikX" width="{w}" height="{h}"{st}{cls}></picture>')


def header(active):
    cur = ' aria-current="page"'
    links = ''.join(f'<a href="{h}"{cur if h == active else ""}>{t}</a>' for h, t in NAV)
    return f'''<header class="site-head">
<div class="wrap">
<div class="brand"><a class="brand-home" href="{KB_HOME}"><img class="mark" src="/assets/img/kaagaz-banao-mark.svg" alt="" width="34" height="34"><span class="name">Kaagaz Banao</span></a><a class="by" href="/" title="TaqnikX home">by {txo('mark')}</a></div>
<nav class="site-nav" aria-label="Main">{links}</nav>
<a class="btn btn-p btn-sm head-cta" href="{CHROME}">Add to Chrome — free</a>
</div>
</header>
'''


FOOTER = f'''<footer class="site-foot">
<div class="wrap">
<div class="logo"><a href="/">{txo('full', 64)}</a><p>Simple software for everyday office work · © {UPDATED.year} TaqnikX</p>{social_links()}</div>
<div class="foot-cols">
<div><b>Kaagaz Banao</b><a href="{KB_HOME}">Overview</a><a href="{HOWTO}">How to make an SOP</a><a href="{TPL}">SOP templates</a><a href="{CMP}">Compare</a><a href="{KPRIV}">Extension privacy</a></div>
<div><b>Get it</b><a href="{CHROME}">Chrome Web Store</a><a href="{EDGE}">Edge Add-ons</a><a href="https://youtu.be/{YT_ID}">Watch the demo</a></div>
<div><b>TaqnikX</b><a href="/">Home</a><a href="/#products">Products</a><a href="/#about">About</a><a href="/privacy/">Website privacy</a><span>{EMAIL}</span></div>
</div>
</div>
</footer>
<script src="/assets/site.js" defer></script>
</body>
</html>
'''


def cta_band(title='Stop writing SOPs by hand.', sub='Free for Chrome and Edge. No sign-up.'):
    return f'''<section><div class="wrap"><div class="cta-band">
<div><h2>{title}</h2><p>{sub}</p></div>
<div class="btns"><a class="btn btn-p" href="{CHROME}">Add to Chrome</a><a class="btn btn-band" href="{EDGE}">Add to Edge</a></div>
</div></div></section>
'''


def crumbs(items):
    lis = ''.join(f'<li><a href="{h}">{e(t)}</a></li>' if h else f'<li aria-current="page">{e(t)}</li>' for h, t in items)
    ld = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': t, **({'item': SITE + h} if h else {})} for i, (h, t) in enumerate(items)]}
    return f'<nav class="crumbs wrap" aria-label="Breadcrumb"><ol>{lis}</ol></nav>\n<script type="application/ld+json">{json.dumps(ld)}</script>\n'


def ld(obj):
    return f'<script type="application/ld+json">{json.dumps(obj, ensure_ascii=False)}</script>\n'


ICON = {
    'lock': '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    'pen': '<path d="M4 20h4L19 9l-4-4L4 16v4Z"/>',
    'doc': '<path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M10 13h6M10 17h6"/>',
    'video': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m10 9 5 3-5 3z"/>',
    'brand': '<circle cx="12" cy="12" r="9"/><circle cx="8.5" cy="10" r="1.2"/><circle cx="12" cy="7.5" r="1.2"/><circle cx="15.5" cy="10" r="1.2"/>',
    'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
}


def icon(name):
    return f'<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="color:var(--acc)" aria-hidden="true">{ICON[name]}</svg>'


def write(path, text):
    out = ROOT / path.strip('/') / 'index.html' if not path.endswith('.html') else ROOT / path.strip('/')
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding='utf-8')
    print('wrote', out.relative_to(ROOT))

# ---------------------------------------------------------------- pages

FAQ = [
    ('Is Kaagaz Banao really free?', 'Yes. Every feature on this page is free, with no limit on guides and no sign-up.'),
    ('Where are my guides stored?', 'Only in your browser, on your own computer. TaqnikX never receives them.'),
    ('Does it work outside the browser?', 'No. It records websites in Chrome and Microsoft Edge, not desktop apps.'),
    ('Can I put my company logo on the SOP?', 'Yes. Open Export › Branding and add your logo, colour and company name.'),
    ('Can I make guides in Hindi?', 'Yes. Kaagaz Banao can translate a guide into Hindi and 12 other languages on your computer.'),
]


def home():
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]}
    app_ld = {'@context': 'https://schema.org', '@type': 'SoftwareApplication', 'name': 'Kaagaz Banao',
              'applicationCategory': 'BusinessApplication', 'operatingSystem': 'Chrome, Microsoft Edge',
              'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'INR'},
              'description': 'Records your clicks and turns them into a step-by-step guide or a formal SOP with screenshots.',
              'publisher': {'@type': 'Organization', 'name': 'TaqnikX', 'url': SITE, 'email': EMAIL,
                            'logo': SITE + '/assets/img/taqnikx-logo-original.png'}}
    faqs = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in FAQ)
    feats = [('lock', 'Private by design', 'Passwords, card, Aadhaar and PAN numbers, emails and phones are blurred before a screenshot is saved.'),
             ('pen', 'Edit in seconds', 'Arrows, boxes, text, crop and blur. Reorder, merge and split guides.'),
             ('doc', 'Export anywhere', 'PDF, Word, PowerPoint, HTML, Markdown, screenshots or JSON.'),
             ('video', 'Video', 'Turn a guide into a short video with captions and music, made on your computer.'),
             ('brand', 'Your brand', 'Your logo, colour and company name on every export.'),
             ('globe', '13 languages', 'Translate a guide on your computer with the browser\'s built-in translator.')]
    feat_html = ''.join(f'<div class="card">{icon(i)}<h3>{t}</h3><p>{d}</p></div>' for i, t, d in feats)
    langs = ['हिन्दी', 'मराठी', 'বাংলা', 'தமிழ்', 'తెలుగు', 'ಕನ್ನಡ', 'Español', 'Français', 'Deutsch', 'Português', 'Bahasa Indonesia', '日本語', '中文']
    steps = [('record.jpg', 'Recording a task', 'Press Start recording', 'Open the website you want to explain and click the Kaagaz Banao icon.'),
             ('privacy-blur.jpg', 'Private details blurred', 'Do your task as usual', 'Every click and field becomes a numbered step with a screenshot. Private details are blurred.'),
             ('sop-preview.jpg', 'SOP preview', 'Press Stop and export', 'Edit, then download a PDF, Word file, formal SOP, PowerPoint or video.')]
    step_html = ''.join(f'<div class="card step-card"><img src="/assets/img/{img}" alt="{alt}" width="1100" height="688" loading="lazy"><div class="in"><div class="t"><span class="num">{i+1}</span><h3>{t}</h3></div><p style="margin-top:12px">{d}</p></div></div>'
                        for i, (img, alt, t, d) in enumerate(steps))
    return head(KB_HOME, 'Kaagaz Banao — free SOP and step-by-step guide maker for Chrome and Edge',
                'Record your clicks once and get a step-by-step guide or a formal SOP with screenshots. Free, no sign-up, nothing leaves your computer. By TaqnikX.',
                ld(app_ld) + ld(faq_ld)) + header(KB_HOME) + f'''<main id="main">
<section class="hero"><div class="wrap">
<div class="hero-text">
<span class="pill">New · SOP documents with preview</span>
<h1>Do the task once.<br>Get the SOP.</h1>
<p class="lead">Kaagaz Banao records your clicks and writes a step-by-step guide or a formal SOP, with screenshots, in clear language. No sign-up. Nothing leaves your computer.</p>
<div class="btns">
<a class="btn btn-p" href="{CHROME}">Add to Chrome — free</a>
<a class="btn btn-g" href="{EDGE}">Add to Edge</a>
<a class="btn btn-t" href="#demo"><svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="currentColor"/><path d="m10 8 6 4-6 4z" fill="var(--paper)"/></svg>Watch the demo</a>
</div>
<ul class="ticks"><li>No account</li><li>Passwords and ID numbers blurred</li><li>13 languages</li></ul>
</div>
<div class="hero-shot">
<div class="browser"><div class="dots" aria-hidden="true"><span></span><span></span><span></span></div><img src="/assets/img/guide.jpg" alt="A guide made by Kaagaz Banao, with numbered steps and screenshots" width="1100" height="688"></div>
<div class="float-note"><b>Steps written for you</b>while you work</div>
</div>
</div></section>

<div class="white strip"><div class="wrap"><b>Made for</b><span>HR teams</span><span>Customer support</span><span>IT help desks</span><span>CA and tax offices</span><span>Trainers</span><span>Anyone filling government forms</span></div></div>

<section id="demo" class="band"><div class="wrap">
<div class="video-head">
<div><div class="eyebrow">Promo video</div><h2 class="h2">See Kaagaz Banao in action</h2><p class="lead" style="margin:0">From installing it from the store to recording, editing and exporting an SOP, in one short video.</p></div>
<div class="made-by">A product by <img src="/assets/img/txo-silver.png" alt="TaqnikX — Tech-nik-X" width="654" height="252"></div>
</div>
<button class="yt" type="button" data-yt="{YT_ID}" aria-label="Play the Kaagaz Banao promo video">
<img src="https://i.ytimg.com/vi/{YT_ID}/maxresdefault.jpg" alt="" loading="lazy" onerror="this.remove()">
<span class="play"><span><svg width="38" height="38" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z" fill="#fff"/></svg></span></span>
<span class="label"><svg width="22" height="16" viewBox="0 0 22 16" aria-hidden="true"><rect width="22" height="16" rx="4" fill="#FF0000"/><path d="m9 4.5 5.5 3.5L9 11.5z" fill="#fff"/></svg>Play video</span>
</button>
<p class="video-note">The video loads from YouTube when you press play. <a href="https://youtu.be/{YT_ID}" style="color:#f0895f">Open on YouTube</a></p>
</div></section>

<section><div class="wrap">
<div class="eyebrow">How it works</div><h2 class="h2" style="margin-bottom:36px">Three steps, two minutes</h2>
<div class="grid3">{step_html}</div>
</div></section>

<section class="alt"><div class="wrap split">
<div>
<div class="eyebrow">SOP documents</div><h2 class="h2">Formal SOPs, ready for audits</h2>
<p class="lead">Fill in a few details once. Kaagaz Banao lays out the rest the way auditors expect, and shows you the PDF before you download it.</p>
<ul class="checks"><li>Document no. and version</li><li>Effective and review date</li><li>Purpose and scope</li><li>Steps numbered 3.1, 3.2…</li><li>Revision history</li><li>Prepared, reviewed, approved</li></ul>
<div class="btns"><a class="btn btn-p" href="{TPL}">See SOP templates</a><a class="btn btn-g" href="{HOWTO}">How to write an SOP</a></div>
</div>
<div><img class="shot" src="/assets/img/sop-preview.jpg" alt="SOP preview before download" width="1100" height="739" loading="lazy"></div>
</div></section>

<section><div class="wrap">
<div class="eyebrow">Everything included, free</div><h2 class="h2" style="margin-bottom:36px">Built for real work</h2>
<div class="grid3">{feat_html}</div>
<ul class="langs" aria-label="Languages">{''.join(f'<li lang="und">{l}</li>' for l in langs)}</ul>
</div></section>

<section class="white"><div class="wrap">
<h2 class="h2" style="font-size:38px;margin-bottom:24px">Questions</h2>
<div class="faq">{faqs}</div>
</div></section>
{cta_band()}
</main>
''' + FOOTER


def howto():
    toc = [('what', 'What is an SOP?'), ('parts', 'The 6 parts of an SOP'), ('steps', 'Write one in 5 steps'),
           ('fast', 'Make one in 2 minutes'), ('mistakes', 'Common mistakes'), ('faq', 'FAQ')]
    faq = [('How long should an SOP be?', 'As short as the task allows. Most web tasks fit in 5 to 15 steps.'),
           ('What is the difference between an SOP and a work instruction?', 'An SOP covers the whole process and who is responsible for it. A work instruction covers one task in detail.'),
           ('Can I write an SOP in Hindi?', 'Yes. Kaagaz Banao can translate a guide into Hindi and 12 other languages.')]
    art = {'@context': 'https://schema.org', '@type': 'Article', 'headline': 'How to make an SOP, with a free template',
           'dateModified': UPDATED.isoformat(), 'author': {'@type': 'Organization', 'name': 'TaqnikX'},
           'publisher': {'@type': 'Organization', 'name': 'TaqnikX', 'logo': {'@type': 'ImageObject', 'url': SITE + '/assets/img/taqnikx-logo-original.png'}},
           'image': SITE + '/assets/img/sop-preview.jpg'}
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}
    parts = [('1. Document control', 'Number, version, effective date, department.'), ('2. Purpose', 'Why the procedure exists.'),
             ('3. Scope', 'Who and what it applies to.'), ('4. Procedure', 'Numbered steps (3.1, 3.2…) with screenshots.'),
             ('5. Revision history', 'What changed, when and by whom.'), ('6. Approvals', 'Prepared, reviewed and approved by.')]
    return head(HOWTO, 'How to make an SOP (with free templates) — Kaagaz Banao',
                'What an SOP is, its 6 parts, how to write one in 5 steps, common mistakes, and how to make one in 2 minutes by recording the task once.',
                ld(art) + ld(faq_ld)) + header(HOWTO) + crumbs([('/', 'TaqnikX'), (KB_HOME, 'Kaagaz Banao'), (None, 'How to make an SOP')]) + f'''<main id="main" class="wrap article-wrap">
<aside class="toc" aria-label="On this page"><b>On this page</b>{''.join(f'<a href="#{i}">{t}</a>' for i, t in toc)}</aside>
<article class="prose">
<div class="eyebrow">Guide</div>
<h1>How to make an SOP, with a free template</h1>
<div class="meta"><span>By TaqnikX</span><span>·</span><span>8 min read</span><span>·</span><span>Updated {UPDATED.strftime('%d %b %Y')}</span></div>
<p id="what">A Standard Operating Procedure (SOP) is a written, step-by-step description of how a task is done, so that anyone in the team can do it the same way, every time. Good SOPs make training faster, cut mistakes and help you pass audits.</p>
<h2 id="parts">The 6 parts of an SOP</h2>
<div class="parts">{''.join(f'<div><b>{a}</b>{b}</div>' for a, b in parts)}</div>
<figure><img class="shot" src="/assets/img/sop-preview.jpg" alt="Example SOP page with a document control table" width="1100" height="739" loading="lazy"><figcaption>An SOP made with Kaagaz Banao: document control, purpose, scope and numbered steps.</figcaption></figure>
<h2 id="steps">Write one in 5 steps</h2>
<ol>
<li>Pick one task with a clear start and end, like “Issue a refund”.</li>
<li>Do it once yourself, noting every click and screen.</li>
<li>Write each step as one instruction: “Click the <b>Save</b> button.”</li>
<li>Add the purpose, the scope and who approves it.</li>
<li>Ask someone who has never done the task to follow it, and fix what confuses them.</li>
</ol>
<div class="tip"><b>Tip:</b> Blur passwords, customer names and ID numbers before you share an SOP. Kaagaz Banao does this for you.</div>
<div id="fast" class="inline-cta">
<img src="/assets/img/kaagaz-banao-mark.svg" alt="" width="56" height="56">
<div class="t"><b>Make your SOP in 2 minutes</b><span>Record the task once. Kaagaz Banao writes the steps and the full SOP layout. Free, no sign-up.</span></div>
<div class="side"><a class="btn btn-p" href="{CHROME}">Add to Chrome</a><a class="link" href="{KB_HOME}#demo">▶ Watch the demo</a></div>
</div>
<h2 id="mistakes">Common mistakes</h2>
<ul>
<li><b>Two actions in one step.</b> Split them so nobody skips half.</li>
<li><b>No screenshots.</b> People follow pictures faster than text.</li>
<li><b>No version number.</b> Nobody knows which copy is current.</li>
<li><b>No owner.</b> Name who keeps the SOP up to date.</li>
</ul>
<h2 id="faq">FAQ</h2>
<div class="faq">{''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq)}</div>
<h2 style="font-size:22px">Related</h2>
<div class="related"><a href="{TPL}"><b>SOP templates</b><span>HR, support, government forms, IT</span></a><a href="{CMP}"><b>Kaagaz Banao vs Scribe vs Tango</b><span>Price, privacy and features</span></a></div>
</article>
</main>
''' + FOOTER


def mini(t):
    return f'''<div class="mini" aria-hidden="true"><div class="hd"><b>{t["code"]}</b><span>Version 1.0 · Page 1 of {t["pages"]}</span></div>
<div class="tt">SOP: {e(t["title"])}</div>
<table><tbody><tr><td class="k">Department</td><td>{t["dept"]}</td><td class="k">Effective</td><td>[Date]</td></tr><tr><td class="k">Prepared by</td><td>[Name]</td><td class="k">Approved by</td><td>[Name]</td></tr></tbody></table>
<div><b>1. Purpose</b> — {e(t["purpose"])}</div><div style="margin-top:4px"><b>2. Scope</b> — {e(t["scope"])}</div></div>'''


def templates_index():
    cats = [('all', 'All')] + [(t['cat'], t['catname']) for t in TEMPLATES]
    chips = ''.join(f'<button class="chip" type="button" data-filter="{c}" aria-pressed="{str(c == "all").lower()}">{n}</button>' for c, n in cats)
    cards = ''.join(f'''<article class="tcard" data-cat="{t["cat"]}">{mini(t)}
<div class="body"><div class="row"><h2><a href="{t["url"]}">{t["name"]}</a></h2><span class="facts">{len(t["steps"])} steps · {t["pages"]} pages</span></div>
<p>{t["card"]}</p>
<div class="btns"><a class="btn btn-p btn-sm" href="{t["url"]}">View template</a><a class="btn btn-g btn-sm" href="{DL}{t["file"]}.docx" download>Word</a><a class="btn btn-g btn-sm" href="{DL}{t["file"]}.pdf" download>PDF</a></div></div></article>''' for t in TEMPLATES)
    return head(TPL, 'Free SOP templates (Word and PDF) — HR, support, government, IT',
                'Free SOP templates with document control, purpose, scope, numbered steps, revision history and sign-off. Download as Word or PDF, or record your own.') + header(TPL) + f'''<main id="main">
<section class="page-head"><div class="wrap">
<div class="eyebrow">Free SOP templates</div>
<h1>SOP templates you can download or record yourself</h1>
<p class="lead">Each template has the full SOP layout: document control, purpose, scope, responsibilities, numbered steps, revision history and sign-off. Download it as Word or PDF.</p>
<div class="chips" role="group" aria-label="Filter templates">{chips}</div>
</div></section>
<section style="padding-top:12px"><div class="wrap tcards">{cards}</div></section>
{cta_band('Need an SOP for your own task?', 'Record it once with Kaagaz Banao and get the same layout with your own screenshots.')}
</main>
''' + FOOTER


def template_page(t):
    others = [o for o in TEMPLATES if o is not t]
    steps = ''.join(f'<li><b>3.{i+1}</b><span>{s}</span></li>' for i, s in enumerate(t['steps']))
    roles = ''.join(f'<li>{e(r)}</li>' for r in t['roles'])
    return head(t['url'], f'{t["name"]} SOP template (free, Word and PDF) — Kaagaz Banao',
                f'Free {t["name"].lower()} SOP template: {t["card"].rstrip(".").lower()}. Document control, {len(t["steps"])} numbered steps, revision history and sign-off. Download Word or PDF.') + header(TPL) + crumbs([('/', 'TaqnikX'), (KB_HOME, 'Kaagaz Banao'), (TPL, 'SOP templates'), (None, t['name'])]) + f'''<main id="main" class="wrap tpl-wrap">
<div class="tpl-main">
<div class="eyebrow">{t["catname"]} template</div>
<h1>{t["name"]} SOP template</h1>
<p class="lead">{t["intro"]} Change the names and dates, or record your own system with Kaagaz Banao to add real screenshots.</p>
<div class="doc">
<div class="dh"><div class="dt">SOP: {e(t["title"])}</div><div class="dm"><img src="/assets/img/kaagaz-banao-mark.svg" alt="" width="16" height="16">Kaagaz Banao · Guides &amp; SOPs</div></div>
<div class="tbl"><table><tbody>
<tr><td class="k">Document no.</td><td>{t["code"]}</td><td class="k">Version</td><td>1.0</td></tr>
<tr><td class="k">Department</td><td>{t["dept"]}</td><td class="k">Effective date</td><td>[Date]</td></tr>
<tr><td class="k">Prepared by</td><td>[Name, role]</td><td class="k">Approved by</td><td>[Name, role]</td></tr>
</tbody></table></div>
<h2>1. Purpose</h2><p>{e(t["purpose"])}</p>
<h2>2. Scope</h2><p>{e(t["scope"])}</p>
<h2>3. Procedure</h2><ol>{steps}</ol>
<h2>4. Responsibilities</h2><ul style="padding-left:20px">{roles}</ul>
<h2>5. Revision history</h2>
<div class="tbl"><table><thead><tr><th>Version</th><th>Date</th><th>Change</th><th>By</th></tr></thead><tbody><tr><td>1.0</td><td>[Date]</td><td>First issue</td><td>[Name]</td></tr></tbody></table></div>
<h2>6. Approval</h2>
<div class="tbl"><table class="sign"><tbody><tr><td class="k">Prepared by</td><td></td><td class="k">Reviewed by</td><td></td><td class="k">Approved by</td><td></td></tr></tbody></table></div>
</div>
<h2 class="h2" style="font-size:30px;margin-top:44px">What this template covers</h2>
<ul style="font-size:17px;line-height:1.75;color:var(--ink2);padding-left:22px">{''.join(f'<li>{c}</li>' for c in t["covers"])}</ul>
</div>
<aside class="tpl-side">
<div class="side-box"><b style="font-size:17px">Download this template</b>
<a class="btn btn-p" href="{DL}{t["file"]}.docx" download>Download Word (.docx)</a>
<a class="btn btn-g" href="{DL}{t["file"]}.pdf" download>Download PDF</a>
<small>{len(t["steps"])} steps · {t["pages"]} pages · free</small></div>
<div class="side-box dark"><b class="serif" style="font-size:22px">Make it with your own screens</b>
<span>Record your system once. Kaagaz Banao fills this same layout with your real steps and screenshots.</span>
<a class="btn btn-p" href="{CHROME}">Add to Chrome — free</a></div>
<div class="side-box"><b>More templates</b>{''.join(f'<a class="plain" href="{o["url"]}">{o["name"]}</a>' for o in others)}</div>
</aside>
</main>
''' + FOOTER


def compare():
    rows = [
        ('Price', 'Free', 'Free Basic plan (up to 10 guides). Pro Personal $25/month billed yearly ($35 monthly). Pro Team $13 per seat/month billed yearly, 5 seats minimum.', 'Free plan. Pro from $22 per user/month billed yearly for 1–2 users, $15 for 3 or more.'),
        ('Account needed', '<span class="y">No</span>', 'Yes', 'Yes'),
        ('Where guides are kept', 'In your browser, on your computer', "Scribe's cloud", "Tango's cloud"),
        ('PDF export', '<span class="y">Free</span>', 'Pro plans', 'Pro plans'),
        ('Word (.docx) export', '<span class="y">Free</span>', '<span class="m">Not listed on pricing page</span>', '<span class="m">Not listed on pricing page</span>'),
        ('Blur sensitive data', '<span class="y">Automatic, free</span>', 'Pro plans', 'Paid plans; automatic blur on Enterprise'),
        ('Your logo and colours', '<span class="y">Free</span>', 'Pro plans', 'Paid plans'),
        ('Formal SOP layout (doc no., version, sign-off)', '<span class="y">Free</span>', '<span class="m">Not listed on pricing page</span>', '<span class="m">Not listed on pricing page</span>'),
        ('Translation', '<span class="y">13 languages, free</span>', 'Enterprise', '<span class="m">Not listed on pricing page</span>'),
        ('Desktop apps (outside the browser)', '<span class="n">No</span> — Chrome and Edge only', 'Pro plans', 'Pro plans'),
        ('Shared team workspace and view analytics', '<span class="n">No</span> — share files instead', 'Yes', 'Yes'),
    ]
    body = ''.join(f'<tr><th scope="row">{a}</th><td class="us">{b}</td><td>{c}</td><td>{d}</td></tr>' for a, b, c, d in rows)
    return head(CMP, 'Kaagaz Banao vs Scribe vs Tango — price, privacy and features',
                'An honest comparison of Kaagaz Banao, Scribe and Tango: price, sign-up, where guides are kept, PDF and Word export, blur, branding and SOP layout.') + header(CMP) + f'''<main id="main">
<section class="page-head"><div class="wrap">
<div class="eyebrow">Compare</div>
<h1>Kaagaz Banao vs Scribe vs Tango</h1>
<p class="lead">All three turn clicks into step-by-step guides. They differ in price, where your guides are kept, and what you get without paying.</p>
<span class="checked">Last checked: {CHECKED}</span>
</div></section>
<section style="padding-top:16px;padding-bottom:40px"><div class="wrap">
<div class="scroll"><table class="ctable">
<caption class="skip">Feature comparison</caption>
<thead><tr><th scope="col" style="width:24%"><span class="skip">Feature</span></th><th scope="col" class="us">Kaagaz Banao</th><th scope="col">Scribe</th><th scope="col">Tango</th></tr></thead>
<tbody>{body}</tbody></table></div>
<p class="small-note">Scribe and Tango plans and prices are taken from their own websites on {CHECKED} and may have changed since. Please check <a href="https://scribe.com/pricing">scribe.com/pricing</a> and <a href="https://www.tango.ai/compare/tango-vs-scribe">tango.ai</a> for current details. Prices are in US dollars before tax. Scribe and Tango are trademarks of their owners; TaqnikX is not connected with either company.</p>
</div></section>
<section style="padding-top:24px;padding-bottom:40px"><div class="wrap grid2">
<div class="card"><h2>Choose Kaagaz Banao if…</h2><ul><li>you want PDF, Word and SOP exports without paying</li><li>you don't want to create an account</li><li>your guides must stay on your computer</li><li>you need guides in Hindi or other Indian languages</li></ul></div>
<div class="card"><h2>Choose Scribe or Tango if…</h2><ul><li>you need to record desktop apps, not only websites</li><li>your team wants one shared online workspace</li><li>you want to see who viewed each guide</li><li>you can pay per user each month</li></ul></div>
</div></section>
{cta_band('Try it on your next task', 'Free for Chrome and Edge. No sign-up.')}
</main>
''' + FOOTER


def privacy():
    return head(KPRIV, 'Privacy policy — Kaagaz Banao by TaqnikX',
                'Kaagaz Banao keeps your guides and screenshots on your own computer. No account, no servers, no analytics. Read the full privacy policy.') + header(KPRIV) + f'''<main id="main" class="wrap tpl-wrap" style="padding-top:56px">
<article class="prose tpl-main" style="max-width:720px">
<div class="eyebrow">Privacy policy</div>
<h1>Your guides never leave your computer</h1>
<div class="meta"><span>Effective date: 15 November 2026</span><span>·</span><span>Applies to the Kaagaz Banao extension for Chrome and Edge</span></div>
<div class="zeros"><div><b>0</b>accounts or sign-ups</div><div><b>0</b>screenshots sent to us</div><div><b>0</b>analytics or ad code</div></div>
<p>Kaagaz Banao is a browser extension that records the steps you take in your browser and turns them into a step-by-step guide with screenshots.</p>
<h2>What the extension handles</h2>
<p>Only while you are recording, Kaagaz Banao records:</p>
<ul><li>Screenshots of the tab you are recording</li><li>The pages you visit (title and address)</li><li>The buttons and links you click and their labels</li><li>Text you type into fields, except what the privacy setting hides (see below)</li></ul>
<h2>Where your data is stored</h2>
<p>Everything stays on your computer, in your browser's local storage. Kaagaz Banao has no servers. It does not upload, sell, share or transfer your data to anyone, and it contains no analytics or advertising code.</p>
<h2>How sensitive data is protected</h2>
<p>The "Hide my personal details" setting is on when you install the extension. While it is on, the extension blurs these before a screenshot is saved and leaves them out of the steps: passwords and OTP, PIN and CVV fields; card, Aadhaar and PAN numbers; API keys and login tokens; email addresses; phone numbers; and what you type into fields for your name, date of birth, address, username and captcha. Login codes and tokens are also removed from page addresses.</p>
<p>If you turn the setting off (for example to record with test data), you choose which of these stay hidden. Passwords stay hidden unless you untick them. Your choice is saved on your computer. Areas a website marks as private for Kaagaz Banao are always hidden. You can blur any other area yourself before sharing a guide.</p>
<h2>Sharing</h2>
<p>Guides leave your computer only when you export or copy them yourself (for example as a PDF or Word file). What you do with an exported file is up to you.</p>
<h2>Deleting your data</h2>
<p>Delete any guide from the Kaagaz Banao library at any time. Uninstalling the extension deletes all guides and screenshots it stored.</p>
<h2>Permissions</h2>
<p>The extension asks for access to websites so it can take screenshots of, and record steps on, the site you choose to record. It does nothing on a site unless you have started a recording.</p>
<h2>This website</h2>
<p>taqnikx.in has no analytics or advertising code and sets no cookies. Fonts load from Google Fonts. The promo video loads from YouTube (privacy-enhanced mode) only when you press play.</p>
<h2>Changes</h2>
<p>If this policy changes, the new version will be posted at this address with a new effective date.</p>
<h2>Contact</h2>
<p>Questions: {EMAIL}</p>
</article>
<aside class="tpl-side">
<div class="side-box"><h2 class="serif" style="font-size:26px;margin:0">Support</h2>
<p style="margin:0;color:var(--ink2);font-size:15.5px;line-height:1.55">Found a bug or need a feature? Email us. You can also use "Send feedback" at the bottom of the extension.</p>
<div class="copy-row"><span>{EMAIL}</span><button class="btn btn-g" type="button" data-copy="{EMAIL}">Copy</button></div></div>
<div class="side-box"><b style="font-size:17px">Quick help</b><a class="plain" href="{HOWTO}">How to make an SOP</a><a class="plain" href="{TPL}">SOP templates</a><a class="plain" href="{KB_HOME}#demo">Watch the demo</a></div>
<div class="side-box dark"><div class="made-box"><img src="/assets/img/txo-silver.png" alt="TaqnikX — Tech-nik-X" width="654" height="252"><span>Makers of Kaagaz Banao</span></div></div>
</aside>
</main>
''' + FOOTER


def notfound():
    return head('/404.html', 'Page not found — TaqnikX', 'This page does not exist.', '<meta name="robots" content="noindex">\n') + company_header(dark=False) + f'''<main id="main"><section class="page-head"><div class="wrap">
<div class="eyebrow">404</div><h1>This page isn't here</h1>
<p class="lead">The link may be old or mistyped. Try one of these instead.</p>
<div class="btns"><a class="btn btn-p" href="/">TaqnikX home</a><a class="btn btn-g" href="{KB_HOME}">Kaagaz Banao</a><a class="btn btn-g" href="{TPL}">SOP templates</a></div>
</div></section></main>
''' + FOOTER

# ---------------------------------------------------------------- company pages


def company_header(dark=True):
    logo = ('<img src="/assets/img/txo-silver-mark.png" alt="TaqnikX" width="654" height="198">' if dark else txo('mark'))
    return f'''<header class="co-head{' on-dark' if dark else ''}">
<div class="wrap">
<a class="co-logo" href="/">{logo}</a>
<nav class="co-nav" aria-label="Main"><a href="/#products">Products</a><a href="/#about">About</a><a href="/#contact">Contact</a></nav>
<a class="btn btn-sm {'btn-band' if dark else 'btn-g'} co-cta" href="{KB_HOME}">Try Kaagaz Banao</a>
</div>
</header>
'''


def company_home():
    org = {'@context': 'https://schema.org', '@type': 'Organization', 'name': 'TaqnikX', 'alternateName': 'Tech-nik-X', 'url': SITE + '/',
           'logo': SITE + '/assets/img/taqnikx-logo-original.png', 'email': EMAIL, 'sameAs': [u for _, u, _ in SOCIAL]}
    site = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'TaqnikX', 'url': SITE + '/'}
    return head('/', 'TaqnikX — simple software for everyday office work',
                'TaqnikX makes small, focused tools that save hours of paperwork: free to start, private by default and ready for Indian languages. Makers of Kaagaz Banao.',
                ld(org) + ld(site)) + '<div class="co-hero-bg">' + company_header() + f'''<section class="co-hero" id="main"><div class="wrap">
<img class="co-hero-logo" src="/assets/img/txo-silver.png" alt="TaqnikX — Tech-nik-X" width="654" height="252">
<h1>Simple software for everyday office work.</h1>
<p>TaqnikX makes small, focused tools that save hours of paperwork. Free to start, private by default, and ready for Indian languages.</p>
<div class="btns"><a class="btn btn-p" href="#products">See our products</a><a class="btn btn-band" href="#contact">Talk to us</a></div>
</div></section></div>
<main>
<section id="products"><div class="wrap">
<div class="eyebrow">Products</div><h2 class="h2" style="margin-bottom:32px">What we make</h2>
<article class="product">
<img class="product-art" src="/assets/img/og-image.jpg" alt="Kaagaz Banao: do the task once, get the guide" width="1400" height="560">
<div class="product-body">
<div class="product-title"><img src="/assets/img/kaagaz-banao-mark.svg" alt="" width="44" height="44"><h3>Kaagaz Banao</h3><span class="live">Live</span></div>
<p>Do a task once in your browser and get a step-by-step guide or a formal SOP with screenshots. Free extension for Chrome and Edge.</p>
<ul class="tags"><li>SOPs</li><li>Training guides</li><li>Blur private details</li><li>13 languages</li></ul>
<div class="btns"><a class="btn btn-p" href="{KB_HOME}">Explore Kaagaz Banao</a><a class="btn btn-g" href="{CHROME}">Add to Chrome</a></div>
</div>
</article>
</div></section>

<section class="white"><div class="wrap">
<div class="eyebrow">How we build</div><h2 class="h2" style="margin-bottom:32px">Three promises in every TaqnikX product</h2>
<div class="grid3">
<div class="card">{icon('lock')}<h3>Private by default</h3><p>Your work stays on your computer unless you choose to share it. No account needed to start.</p></div>
<div class="card">{icon('pen')}<h3>Free to start</h3><p>The core of every product is free, so anyone can try it on real work today.</p></div>
<div class="card">{icon('globe')}<h3>Your language</h3><p>Plain English, Hindi and other Indian languages, because office work isn't only in English.</p></div>
</div>
</div></section>

<section id="about"><div class="wrap split">
<div>
<div class="eyebrow">About</div><h2 class="h2">Tech-nik-X: technique, made simple</h2>
<p class="lead" style="margin-bottom:14px">TaqnikX is a small software company. We build simple tools for the work people do every day in offices, schools and shops: the forms, the steps and the paperwork.</p>
<p class="lead">Our first product, Kaagaz Banao, turns any task done in a browser into a clear guide or SOP. More tools are on the way.</p>
</div>
<div class="about-art"><img src="/assets/img/txo-silver.png" alt="TaqnikX" width="654" height="252" loading="lazy"></div>
</div></section>

<section id="contact" style="padding-top:0"><div class="wrap"><div class="cta-band">
<div><h2>Questions, ideas or partnerships?</h2><p>Write to us. We read every message.</p>{social_links('social on-band')}</div>
<div class="copy-row on-band"><span>{EMAIL}</span><button class="btn btn-band" type="button" data-copy="{EMAIL}">Copy</button></div>
</div></div></section>
</main>
''' + FOOTER


def company_privacy():
    return head('/privacy/', 'Website privacy — TaqnikX',
                'How taqnikx.in handles your data: no analytics, no cookies, no ads. Product privacy policies are linked here.') + company_header(dark=False) + f'''<main id="main" class="wrap tpl-wrap" style="padding-top:56px">
<article class="prose tpl-main" style="max-width:720px">
<div class="eyebrow">Privacy</div>
<h1>Website privacy</h1>
<div class="meta"><span>Effective date: {UPDATED.strftime('%d %B %Y')}</span><span>·</span><span>Applies to taqnikx.in</span></div>
<p>This page covers the taqnikx.in website. Each TaqnikX product has its own privacy policy, linked below.</p>
<h2>What this website collects</h2>
<p>Nothing. taqnikx.in has no analytics or advertising code, no forms and sets no cookies.</p>
<h2>Services the pages load</h2>
<ul><li><b>Google Fonts</b> — the fonts on these pages load from Google's servers, which see your IP address like any website you visit.</li>
<li><b>YouTube</b> — the promo video loads from YouTube (privacy-enhanced mode) only when you press play.</li>
<li><b>GitHub Pages</b> — the site is hosted on GitHub, which keeps standard server logs.</li></ul>
<h2>Product privacy policies</h2>
<ul><li><a href="{KPRIV}">Kaagaz Banao extension privacy policy</a></li></ul>
<h2>Contact</h2>
<p>Questions: {EMAIL}</p>
</article>
</main>
''' + FOOTER

# ---------------------------------------------------------------- downloads


def strip_tags(s):
    return s.replace('<b>', '').replace('</b>', '')


def build_docs():
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt, RGBColor, Cm

    out = ROOT / 'kaagaz-banao' / 'downloads'
    out.mkdir(exist_ok=True)
    ink, accent, grey = RGBColor(0x1F, 0x23, 0x33), RGBColor(0xE4, 0x57, 0x2E), RGBColor(0x6B, 0x70, 0x85)

    def shade(cell, hexcol='F5F3EE'):
        tcPr = cell._tc.get_or_add_tcPr()
        sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), hexcol)
        tcPr.append(sh)

    def page_field(par):
        for kind, text in (('begin', None), (None, 'PAGE'), ('end', None)):
            run = par.add_run()
            if kind:
                fc = OxmlElement('w:fldChar'); fc.set(qn('w:fldCharType'), kind); run._r.append(fc)
            else:
                it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = text; run._r.append(it)

    for t in TEMPLATES:
        d = Document()
        sec = d.sections[0]
        sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
        sec.left_margin = sec.right_margin = Cm(2.0); sec.top_margin = sec.bottom_margin = Cm(2.0)
        st = d.styles['Normal']; st.font.name = 'Arial'; st.font.size = Pt(10.5); st.font.color.rgb = ink
        hp = sec.header.paragraphs[0]; hr = hp.add_run(f'{t["code"]} · Version 1.0'); hr.font.size = Pt(8.5); hr.font.color.rgb = grey
        fp = sec.footer.paragraphs[0]; fr = fp.add_run('Page '); fr.font.size = Pt(8.5); page_field(fp)

        p = d.add_paragraph(); r = p.add_run(f'SOP: {t["title"]}'); r.bold = True; r.font.size = Pt(20); r.font.name = 'Georgia'
        p = d.add_paragraph(); r = p.add_run('Template by Kaagaz Banao · taqnikx.in'); r.font.size = Pt(8.5); r.font.color.rgb = grey
        pPr = p._p.get_or_add_pPr(); bdr = OxmlElement('w:pBdr'); b = OxmlElement('w:bottom')
        for k, v in (('w:val', 'single'), ('w:sz', '18'), ('w:space', '4'), ('w:color', 'E4572E')): b.set(qn(k), v)
        bdr.append(b); pPr.append(bdr)

        tb = d.add_table(rows=3, cols=4); tb.style = 'Table Grid'; tb.alignment = WD_TABLE_ALIGNMENT.CENTER
        vals = [('Document no.', t['code'], 'Version', '1.0'), ('Department', t['dept'], 'Effective date', '[Date]'),
                ('Prepared by', '[Name, role]', 'Approved by', '[Name, role]')]
        for i, row in enumerate(vals):
            for j, v in enumerate(row):
                c = tb.cell(i, j); c.text = v
                if j % 2 == 0: shade(c); c.paragraphs[0].runs[0].bold = True

        def h(text):
            q = d.add_paragraph(); q.paragraph_format.space_before = Pt(12); rr = q.add_run(text); rr.bold = True; rr.font.size = Pt(12)

        h('1. Purpose'); d.add_paragraph(t['purpose'])
        h('2. Scope'); d.add_paragraph(t['scope'])
        h('3. Procedure')
        for i, s in enumerate(t['steps']):
            q = d.add_paragraph(); q.paragraph_format.left_indent = Cm(1.0); q.paragraph_format.first_line_indent = Cm(-1.0)
            rr = q.add_run(f'3.{i+1}\t'); rr.bold = True
            parts = s.split('<b>')
            q.add_run(parts[0])
            for part in parts[1:]:
                bold, rest = part.split('</b>', 1)
                q.add_run(bold).bold = True; q.add_run(rest)
            q2 = d.add_paragraph(); q2.paragraph_format.left_indent = Cm(1.0)
            rr = q2.add_run('[Screenshot — record this step with Kaagaz Banao to add it]'); rr.italic = True; rr.font.size = Pt(8.5); rr.font.color.rgb = grey
        h('4. Responsibilities')
        for r_ in t['roles']: d.add_paragraph(r_, style='List Bullet')
        h('5. Revision history')
        tb = d.add_table(rows=2, cols=4); tb.style = 'Table Grid'
        for j, v in enumerate(('Version', 'Date', 'Change', 'By')):
            c = tb.cell(0, j); c.text = v; shade(c); c.paragraphs[0].runs[0].bold = True
        for j, v in enumerate(('1.0', '[Date]', 'First issue', '[Name]')): tb.cell(1, j).text = v
        h('6. Approval')
        tb = d.add_table(rows=3, cols=3); tb.style = 'Table Grid'
        for j, v in enumerate(('Prepared by', 'Reviewed by', 'Approved by')):
            c = tb.cell(0, j); c.text = v; shade(c); c.paragraphs[0].runs[0].bold = True
            tb.cell(1, j).text = 'Name:'; tb.cell(2, j).text = 'Signature and date:\n\n'
        f = out / f'{t["file"]}.docx'
        d.save(f); print('wrote', f.relative_to(ROOT))
    soffice = shutil.which('soffice') or shutil.which('libreoffice')
    if not soffice:
        print('LibreOffice not found: PDFs not made'); return
    subprocess.run([soffice, '--headless', '--convert-to', 'pdf', '--outdir', str(out), *[str(out / f'{t["file"]}.docx') for t in TEMPLATES]],
                   check=True, stdout=subprocess.DEVNULL)
    print('wrote PDFs in downloads/')

# ---------------------------------------------------------------- main


def main():
    # Pages from before the move to /kaagaz-banao/ are not kept: the site was never live at those addresses.
    write('/', company_home())
    write('/privacy/', company_privacy())
    write(KB_HOME, home())
    write(HOWTO, howto())
    write(TPL, templates_index())
    for t in TEMPLATES:
        write(t['url'], template_page(t))
    write(CMP, compare())
    write(KPRIV, privacy())
    write('/404.html', notfound())
    urls = ['/', KB_HOME, HOWTO, TPL, *[t['url'] for t in TEMPLATES], CMP, KPRIV, '/privacy/']
    (ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      + ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{UPDATED.isoformat()}</lastmod></url>\n' for u in urls)
                                      + '</urlset>\n')
    print('wrote sitemap.xml')
    if '--docs' in sys.argv:
        build_docs()


if __name__ == '__main__':
    main()
