#!/usr/bin/env python3
"""Design-consistency unification for deanshandymanservice.me.
Replaces every page's header/footer with the canonical chrome (from about.html),
normalizes head/script stacks, converts the 10 legacy standalone pages onto the
shared stylesheet system, and sweeps small consistency tells.
Run from the live-repo root. Idempotent-ish: re-running re-applies canonical chrome.
"""
import re, os, sys, json

REPO = os.path.dirname(os.path.abspath(__file__))
os.chdir(REPO)

NAV = [("about.html", "About"), ("services.html", "Services"),
       ("starlink-install.html", "Starlink"), ("gallery.html", "Work"),
       ("faqs.html", "FAQs"), ("contact.html", "Contact")]
CAL = "https://calendar.app.google/TS7Ap1a5Bjmbv7yq9"
FONTS = "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&family=IBM+Plex+Mono:wght@500;600&display=swap"
GTAG_ID = "G-F2BSN968QN"

def header(prefix, active):
    links = []
    for href, label in NAV:
        cls = ' class="active"' if label == active else ""
        links.append(f'                <a href="{prefix}{href}"{cls}>{label}</a>')
    nav = "\n".join(links)
    return f"""<header>
        <div class="container nav-container">
            <a href="{prefix}index.html" class="logo-wrapper">
                <img src="https://deanshandymanservice.me/CtBcYkI.png" alt="Dean's Handyman Service Logo" class="logo-img">
                <div class="logo-text">Dean's<br><span>Handyman Service</span></div>
            </a>

            <div class="menu-toggle" id="mobile-menu-btn" aria-label="Toggle navigation menu">
                <span></span><span></span><span></span>
            </div>

            <nav class="nav-links" id="nav-menu">
{nav}
                <a href="{CAL}" target="_blank" rel="noopener">Book Now</a>
                <a href="tel:2819179914" class="btn-pill"><i class="fas fa-phone-alt me-2"></i>(281) 917-9914</a>
            </nav>
        </div>
    </header>"""

def footer(prefix):
    return f"""<footer>
        <div class="container">
            <div>
                <h4>Dean's Handyman Service</h4>
                <p>Pittsburg, TX 75686<br>Based in Camp County — Starlink installs across TX, AR, LA &amp; OK (free within 20 mi; trip bands to ~110 mi; farther quoted up front)<br>Handyman work in the Pittsburg area (first 20 round-trip miles included in the $150 minimum, then $1.50/mi)<br>Professional tradesman with industrial training</p>
            </div>
            <div>
                <h4>Quick Links</h4>
                <p><a href="{prefix}index.html">Home</a><br>
                <a href="{prefix}about.html">About</a><br>
                <a href="{prefix}services.html">Services</a><br>
                <a href="{prefix}starlink-install.html">Starlink Installation</a><br>
                <a href="{prefix}areas.html">Service Areas</a><br>
                <a href="{prefix}gallery.html">Work</a><br>
                <a href="{prefix}faqs.html">FAQs</a><br>
                <a href="{prefix}contact.html">Contact</a></p>
            </div>
            <div>
                <h4>Contact Me</h4>
                <p>Phone: <a href="tel:2819179914" style="color: var(--primary); text-decoration: none;">(281) 917-9914</a><br>
                Email: <a href="mailto:dean@deanshandymanservice.me" style="color: var(--primary); text-decoration: none;">dean@deanshandymanservice.me</a></p>
            </div>
        </div>
        <div style="text-align: center; margin-top: 4rem; padding-top: 2rem; border-top: 1px solid #334155; font-size: 0.9rem; opacity: 0.8;">
            © 2026 Dean's Handyman Service. All rights reserved.<br>
A 3% processing fee applies to credit card payments.
        </div>
    </footer>"""

FAB = '<a href="tel:2819179914" class="mobile-fab" aria-label="Call Now">📞</a>'

ACTIVE = {
    "index.html": None, "about.html": "About", "services.html": "Services",
    "service-custom-repairs.html": "Services", "service-rv-repair.html": "Services",
    "service-smart-home.html": "Services", "service-site-assessments.html": "Services",
    "home-network.html": "Services",
    "starlink-install.html": "Starlink", "starlink-install-cost.html": "Starlink",
    "starlink-wifi-install.html": "Starlink",
    "gallery.html": "Work", "faqs.html": "FAQs", "contact.html": "Contact",
    "areas.html": None, "privacy.html": None, "thank-you.html": None,
    "404.html": None, "tech-template.html": None,
    "bath-kitchen-refresh.html": "Services", "exterior-repair.html": "Services",
    "property-site-assessment.html": "Services", "smart-home-install.html": "Services",
    "longview-tx.html": "Services", "mt-pleasant-tx.html": "Services",
    "shreveport-la.html": "Services", "texarkana-tx.html": "Services",
    "tyler-tx.html": "Services",
}
CORRIDOR = ["starlink-install-arkadelphia-ar.html", "starlink-install-branson-mo.html",
            "starlink-install-fayetteville-ar.html", "starlink-install-harrison-ar.html",
            "starlink-install-hope-ar.html", "starlink-install-joplin-mo.html",
            "starlink-install-little-rock-ar.html", "starlink-install-springfield-mo.html",
            "starlink-install-texarkana.html", "starlink-install-west-plains-mo.html"]
for c in CORRIDOR:
    ACTIVE[c] = "Starlink"
LEGACY = ["bath-kitchen-refresh.html", "exterior-repair.html", "longview-tx.html",
          "mt-pleasant-tx.html", "property-site-assessment.html", "shreveport-la.html",
          "smart-home-install.html", "starlink-wifi-install.html", "texarkana-tx.html",
          "tyler-tx.html"]
CITY_TITLE_FIX = ["longview-tx.html", "mt-pleasant-tx.html", "shreveport-la.html",
                  "texarkana-tx.html", "tyler-tx.html"]
# Pages with their own inline menu/AOS handlers: do NOT add js/script.js (double-bind risk)
NO_SCRIPTJS_ADD = {"index.html", "faqs.html", "gallery.html", "reviews.html",
                   "privacy.html", "service-site-assessments.html"}

def all_pages():
    out = []
    for root, dirs, fs in os.walk("."):
        dirs[:] = [d for d in dirs if d not in (".git", "images")]
        for f in fs:
            if f.endswith(".html"):
                out.append(os.path.relpath(os.path.join(root, f), "."))
    return sorted(out)

def content_words(html, legacy=False):
    """Words in body excluding chrome (header/footer/topbar/scripts/styles)."""
    m = re.search(r"<body[^>]*>(.*)</body>", html, re.S | re.I)
    b = m.group(1) if m else html
    b = re.sub(r"<script\b.*?</script>", " ", b, flags=re.S | re.I)
    b = re.sub(r"<style\b.*?</style>", " ", b, flags=re.S | re.I)
    b = re.sub(r"<footer\b.*?</footer>", " ", b, flags=re.S | re.I)
    b = re.sub(r'<div class="topbar">.*?</div>\s*</div>', " ", b, flags=re.S | re.I)
    b = re.sub(r"<header\b.*?</header>", " ", b, flags=re.S | re.I)
    if legacy:
        # legacy hero content lives inside <header class="hero">; it was counted above
        # after conversion it sits in <section class="landing-hero">, so add hero words back
        hero = re.search(r'<header class="hero">(.*?)</header>', html, re.S | re.I)
        if hero:
            inner = hero.group(1)
            inner = re.sub(r'<div class="brand">.*?</div>', " ", inner, flags=re.S)
            b += " " + inner
    else:
        hero = re.search(r'<section class="landing-hero">(.*?)</section>', html, re.S | re.I)
        if hero:
            b += " " + hero.group(1)
    b = re.sub(r"<[^>]+>", " ", b)
    b = re.sub(r"&[a-z#0-9]+;", " ", b)
    return len(b.split())

def swap_chrome(html, prefix, active):
    html = re.sub(r"<header\b.*?</header>", lambda _: header(prefix, active),
                  html, count=1, flags=re.S | re.I)
    html = re.sub(r"<footer\b.*?</footer>", lambda _: footer(prefix),
                  html, count=1, flags=re.S | re.I)
    return html

def ensure_fab(html):
    if 'class="mobile-fab"' in html or "class='mobile-fab'" in html:
        return html
    return html.replace("</header>", "</header>\n\n    " + FAB, 1)

def normalize_fab_labels(html):
    html = re.sub(r'(<a href="tel:2819179914" class="mobile-fab" aria-label=")Call[^"]*(")',
                  r"\1Call Now\2", html)
    return html

def ensure_stack(html, prefix, fname):
    """Add FontAwesome/AOS css links if missing; add aos.js / js/script.js if safe."""
    changed = []
    # FontAwesome CSS (faqs/gallery/reviews lack it; pill icon needs it)
    if "font-awesome" not in html:
        html = html.replace(
            f'<link rel="stylesheet" href="{prefix}css/style.css">',
            '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">\n    <link rel="stylesheet" href="' + prefix + 'css/style.css">', 1)
        changed.append("fa-css")
    if "aos@2.3.1/dist/aos.css" not in html:
        html = html.replace(
            '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">',
            '<link href="https://unpkg.com/aos@2.3.1/dist/aos.css" rel="stylesheet">\n    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">', 1)
        changed.append("aos-css")
    # gtag: standard on main pages; add where missing except 404
    if "googletagmanager" not in html and fname != "404.html":
        gtag = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GTAG_ID}"></script>\n'
                f"    <script>\n      window.dataLayer = window.dataLayer || [];\n"
                f"      function gtag(){{dataLayer.push(arguments);}}\n"
                f"      gtag('js', new Date());\n      gtag('config', '{GTAG_ID}');\n    </script>\n    ")
        html = html.replace("<meta charset", gtag + "<meta charset", 1) if "<meta charset" in html \
            else html.replace("<head>", "<head>\n    " + gtag, 1)
        changed.append("gtag")
    # body-end scripts
    has_aos_js = "aos@2.3.1/dist/aos.js" in html
    has_script_js = "js/script.js" in html
    inject = ""
    if not has_aos_js:
        inject += f'<script src="https://unpkg.com/aos@2.3.1/dist/aos.js"></script>\n    '
        changed.append("aos-js")
    if not has_script_js and fname not in NO_SCRIPTJS_ADD:
        inject += f'<script src="{prefix}js/script.js"></script>\n    '
        changed.append("script-js")
    if inject:
        html = html.replace("</body>", "    " + inject + "</body>", 1)
    return html, changed

def convert_legacy(html, fname):
    """Convert one legacy standalone page onto the shared system."""
    notes = []
    # 1. head: standard font URL
    html = re.sub(r'href="https://fonts\.googleapis\.com/css2\?family=Space\+Grotesk[^"]*"',
                  f'href="{FONTS}"', html)
    # 2. head: replace the inline <style> block with the shared stylesheet stack
    stack = ('<link href="https://unpkg.com/aos@2.3.1/dist/aos.css" rel="stylesheet">\n'
             '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">\n'
             '<link rel="stylesheet" href="css/style.css">')
    html, n = re.subn(r"<style>.*?</style>", lambda _: stack, html, count=1, flags=re.S)
    assert n == 1, fname
    notes.append("inline-css->shared-stack")
    # 3. drop the topbar (its rating line duplicates the hero trust badges / reviews)
    html = re.sub(r'\s*<div class="topbar">.*?</div>\s*</div>', "", html, count=1, flags=re.S)
    notes.append("topbar-removed")
    # 4. hero: <header class="hero"> -> <section class="landing-hero">, minus brand row
    m = re.search(r'<header class="hero">\s*<div class="wrap">(.*?)</div>\s*</header>', html, re.S)
    assert m, fname + " hero shape"
    inner = m.group(1)
    inner = re.sub(r'<div class="brand">.*?</div>', "", inner, count=1, flags=re.S)
    # cta buttons: copper primary for Get a Quote (matches homepage), outline for call
    inner = inner.replace('class="btn btn-primary"', 'class="btn btn-accent"')
    inner = inner.replace('class="btn btn-secondary"', 'class="btn btn-outline"')
    # trust row -> trust badges (shared component)
    tm = re.search(r'<div class="trust-row">(.*?)</div>', inner, re.S)
    if tm:
        items = re.findall(r"<span>(.*?)</span>", tm.group(1), re.S)
        badges = "".join(f'<div class="trust-badge">{i}</div>' for i in items)
        inner = inner.replace(tm.group(0), f'<div class="trust-badges">{badges}</div>')
    hero_new = ('<section class="landing-hero">\n  <div class="container" data-aos="fade-up">\n'
                + inner.strip() + "\n  </div>\n</section>")
    html = html[:m.start()] + hero_new + html[m.end():]
    notes.append("hero->landing-hero")
    # 5. body sections: wrap -> container; reveal -> data-aos; buttons in final-cta
    html = html.replace('class="wrap"', 'class="container"')
    html = re.sub(r'class="([^"]*?)\breveal\b\s*([^"]*?)"',
                  lambda mm: 'class="' + (mm.group(1) + mm.group(2)).strip() + '" data-aos="fade-up"', html)
    html = re.sub(r'class="reveal"', 'data-aos="fade-up"', html)
    html = html.replace('class="btn btn-primary"', 'class="btn btn-accent"')
    html = html.replace('class="btn btn-secondary"', 'class="btn btn-outline"')
    # 6. drop the IntersectionObserver reveal script
    html = re.sub(r"<script>\s*document\.addEventListener\('DOMContentLoaded'.*?</script>", "", html, flags=re.S)
    notes.append("reveal->aos")
    return html, notes

def main():
    report = {"pages": {}, "wordcounts": {}}
    for p in all_pages():
        fname = os.path.basename(p)
        prefix = "../" if p.startswith("service-areas/") else ""
        active = ACTIVE.get(fname, "Services" if prefix else None)
        html = open(p, encoding="utf-8").read()
        before = content_words(html, legacy=fname in LEGACY)
        notes = []
        if fname in LEGACY:
            html, n = convert_legacy(html, fname)
            notes += n
        if fname in CITY_TITLE_FIX:
            html = re.sub(r"(<title>[^<]*?)</title>", r"\1 | Dean's Handyman Service</title>", html, count=1)
            notes.append("title-brand-suffix")
        if fname == "404.html":
            # give the error page the standard chrome around its message
            body_inner = re.search(r"<body>\s*(.*?)\s*</body>", html, re.S).group(1)
            html = html.replace(body_inner,
                                header("", None) + "\n\n    <main>\n    " + body_inner +
                                "\n    </main>\n\n    " + footer(""))
            notes.append("chrome-added")
        else:
            html = swap_chrome(html, prefix, active)
            if "<header>" not in html:
                # legacy pages: hero was a <header class="hero">, now a section —
                # insert the canonical site header at the top of <body>
                html = re.sub(r"(<body[^>]*>)", r"\1\n\n    " + header(prefix, active), html, count=1)
                notes.append("header-inserted")
        html = ensure_fab(html)
        html = normalize_fab_labels(html)
        html, stack_notes = ensure_stack(html, prefix, fname)
        notes += stack_notes
        after = content_words(html)
        open(p, "w", encoding="utf-8").write(html)
        report["pages"][p] = notes
        report["wordcounts"][p] = {"before": before, "after": after, "delta": after - before}
    json.dump(report, open("/tmp/unify-report.json", "w"), indent=1)
    bad = {k: v for k, v in report["wordcounts"].items() if v["delta"] < -20}
    print("pages processed:", len(report["pages"]))
    print("wordcount drops beyond -20:", json.dumps(bad, indent=1) if bad else "none")
    for p, n in report["pages"].items():
        if n:
            print(p, "->", ", ".join(n))

if __name__ == "__main__":
    main()
