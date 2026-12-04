"""Builds privacy.html and terms.html.

Run after tools/render.py — it reuses the header, mobile menu and footer from index.html
so all pages stay in sync.

The text comes from the client document "Myers — Privacy Policy & Terms of Use.docx".
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
index = (ROOT / 'index.html').read_text(encoding='utf-8')

def grab(pattern):
    m = re.search(pattern, index, re.S)
    assert m, pattern
    return m.group(0)

def to_home(html):
    # in-page anchors on the landing become links back to it
    return re.sub(r'href="#(?!open-chat)([^"]*)"', lambda m: f'href="index.html#{m.group(1)}"', html)

head = grab(r'<head>.*?</head>')
header = to_home(grab(r'  <header class="header".*?</header>')).replace('class="header"', 'class="header is-scrolled"', 1)
menu = to_home(grab(r'  <div class="mobile-menu".*?\n  </div>'))
footer = grab(r'  <footer class="footer">.*?</footer>')
footer = to_home(footer).replace('href="index.html#top">Back to top', 'href="#top">Back to top')
scripts = grab(r'  <script src="js/main.js[^"]*"></script>\n  <script src="js/cookies.js[^"]*"></script>\n  <script src="https://support.partizan.global[^"]*"[^>]*></script>')

UPDATED = '4 December 2026'
EMAIL = '<a href="mailto:info@myershome.eu">info@myershome.eu</a>'
COOKIE_BTN = '<button type="button" class="footer__link-btn" style="color:var(--gold);text-decoration:underline;text-underline-offset:3px" data-cookie-settings>Cookie settings</button>'


def page(slug, title, description, eyebrow, h1, intro, body_sections):
    toc = '\n'.join(f'          <li><a href="#{sid}">{name}</a></li>' for sid, name, _ in body_sections)
    sections = '\n'.join(
        f'''        <section id="{sid}">
          <h2>{i}. {name}</h2>
{content}
        </section>''' for i, (sid, name, content) in enumerate(body_sections, 1))
    h = head.replace(re.search(r'<title>.*?</title>', head).group(0), f'<title>{title} — Myers</title>')
    h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{description}">', h)
    h = re.sub(r'\s*<meta property="og:[^>]*>', '', h)
    html = f'''<!DOCTYPE html>
<html lang="en">
{h}
<body>

{header}

{menu}

  <main class="legal">
    <div class="container legal__inner">
      <div class="legal__head">
        <span class="eyebrow">{eyebrow}</span>
        <h1 class="h2">{h1}</h1>
        <p class="legal__meta">Last updated: {UPDATED}</p>
      </div>
      <p class="legal__intro">{intro}</p>
      <nav class="legal__toc" aria-label="Contents">
        <strong>Contents</strong>
        <ol>
{toc}
        </ol>
      </nav>
{sections}
    </div>
  </main>

{footer}

{scripts}
</body>
</html>
'''
    (ROOT / slug).write_text(html, encoding='utf-8')
    print('ok', slug, len(html))


def ul(*items):
    return '          <ul>\n' + '\n'.join(f'            <li>{i}</li>' for i in items) + '\n          </ul>'


# ---------------------------------------------------------------- Privacy Policy
privacy = [
    ('who', 'Who we are', f'''          <p>The controller of your personal data is Eshopex s.r.o., ID No. (IČO) 23339217, VAT No. CZ23339217, registered office Křesomyslova 384/17, 140 00 Prague 4 – Nusle, Czech Republic (“we”, “us”).</p>
          <p>Contact for all privacy matters: {EMAIL}.</p>
          <p>We process personal data in accordance with Regulation (EU) 2016/679 (the General Data Protection Regulation, “GDPR”) and applicable Czech law.</p>'''),

    ('data', 'What data we process and why', f'''          <h3>A. Messages you send us (contact form or e-mail)</h3>
{ul('<strong>Data:</strong> your name, e-mail address, phone number (if you provide it) and the content of your message.',
    '<strong>Purpose:</strong> to answer your question about the brand, our products, where to buy them, or a business enquiry.',
    '<strong>Legal basis:</strong> steps taken at your request before a possible contract (Art. 6(1)(b) GDPR), or our legitimate interest in answering enquiries (Art. 6(1)(f) GDPR).',
    '<strong>Retention:</strong> 2 years from our last communication, unless further cooperation follows.')}
          <h3>B. Technical data from your visit</h3>
{ul('<strong>Data:</strong> IP address, browser and device type, date and time of access, pages visited.',
    '<strong>Purpose:</strong> to deliver the Website, keep it secure and fix errors.',
    '<strong>Legal basis:</strong> our legitimate interest in running a secure and functional website (Art. 6(1)(f) GDPR).',
    '<strong>Retention:</strong> in server logs for the period set by our hosting provider.')}
          <h3>C. Analytics (only with your consent)</h3>
{ul('<strong>Data:</strong> pseudonymous information on how visitors use the Website (pages viewed, time on page, approximate location, traffic source).',
    '<strong>Purpose:</strong> to understand which content is useful and improve the Website.',
    '<strong>Legal basis:</strong> your consent (Art. 6(1)(a) GDPR), which you can withdraw at any time.',
    '<strong>Retention:</strong> 14 months, after which Google Analytics deletes the data automatically.')}
          <p>We do not use your data for automated decision-making or profiling with legal or similarly significant effects. We do not sell personal data.</p>'''),

    ('recipients', 'Who receives your data', f'''          <p>We share personal data only with service providers that process it on our behalf and under our instructions:</p>
{ul('Webflow, Inc., San Francisco, California, USA — hosting of the Website and its contact form.',
    'Google Ireland Limited, Gordon House, Barrow Street, Dublin 4, Ireland — Google Analytics (only if you consent). Privacy information: <a href="https://policies.google.com/privacy" target="_blank" rel="noopener">policies.google.com/privacy</a>.',
    'Partizan Security s.r.o., ID No. (IČO) 28909437, Praha, Czech Republic — operation of the e-mail server.')}
          <p>We may also disclose data to public authorities where the law requires it.</p>'''),

    ('transfers', 'Transfers outside the EU', '''          <p>Some of our providers (for example Webflow and Google) are based in the United States or may process data there. Such transfers take place only on the basis of an adequacy decision of the European Commission (the EU–U.S. Data Privacy Framework) or Standard Contractual Clauses approved by the European Commission. You can request a copy of the relevant safeguards using the contact details above.</p>'''),

    ('cookies', 'Cookies', f'''          <p>Cookies are small text files stored on your device when you visit a website. We use the following categories:</p>
{ul('<strong>Necessary cookies</strong> — required for the Website to work properly and to remember your cookie choices. They cannot be switched off.',
    '<strong>Analytical cookies</strong> — help us understand how visitors use the Website. We set them only if you consent.')}
          <p>We do not use advertising cookies on the Website.</p>
          <p>You give or refuse consent in the cookie banner shown on your first visit. You can change your choice at any time via the {COOKIE_BTN} link in the footer, or delete cookies in your browser settings.</p>'''),

    ('links', 'Links to other websites', '''          <p>The Website contains links to e-shops, marketplaces and social networks where Myers products are sold or presented. These sites are run by other companies, which process your data under their own privacy policies. We are not responsible for their processing.</p>'''),

    ('rights', 'Your rights', f'''          <p>Under the GDPR you have the right to:</p>
{ul('request access to your personal data and a copy of it;',
    'have inaccurate data corrected;',
    'have your data erased in the cases set out in the GDPR;',
    'restrict processing;',
    'data portability, where processing is based on consent or a contract;',
    'object to processing based on our legitimate interest;',
    'withdraw your consent at any time, without affecting processing carried out before withdrawal.')}
          <p>To exercise your rights, write to {EMAIL}. We will reply within one month.</p>
          <p>You also have the right to lodge a complaint with the supervisory authority: Úřad pro ochranu osobních údajů (Office for Personal Data Protection), Pplk. Sochora 27, 170 00 Praha 7, Czech Republic, <a href="https://www.uoou.gov.cz" target="_blank" rel="noopener">www.uoou.gov.cz</a>. You may also bring a claim before a court.</p>'''),

    ('changes', 'Changes to this policy', '''          <p>We may update this Privacy Policy when our Website or the law changes. The current version is always published on this page with the date of its last update.</p>'''),
]

# ---------------------------------------------------------------- Terms of Use
terms = [
    ('operator', 'Operator', f'''          <p>The Website is operated by Eshopex s.r.o., ID No. (IČO) 23339217, registered office Křesomyslova 384/17, 140 00 Prague 4 – Nusle, Czech Republic (“we”, “us”). Contact: {EMAIL}.</p>'''),

    ('purpose', 'Purpose of the Website', '''          <p>The Website provides information about the Myers brand and its products. No goods are sold and no contracts are concluded through the Website.</p>
          <p>Myers products are sold by us or by authorised retailers through their own e-shops and marketplaces. Each purchase is governed by the terms and conditions of the seller where you buy, including your consumer rights, warranty and returns.</p>'''),

    ('info', 'Product information', '''          <p>We take care that information on the Website is accurate and up to date. Product descriptions, specifications, images and availability are for information only and may change without notice. Images may differ slightly from the actual product. Binding information is the one given by the seller at the time of your purchase.</p>'''),

    ('ip', 'Intellectual property', '''          <p>The Myers name and logo are trademarks of Partizan Security s.r.o., used under its authorisation. All content on the Website — texts, photographs, graphics, videos, logos and design — is owned by us or used with permission and is protected by copyright and trademark law.</p>
          <p>You may view the content and share links to it for personal, non-commercial purposes. Any other use — copying, modifying, distributing or using the content commercially — requires our prior written consent.</p>'''),

    ('use', 'Acceptable use', f'''          <p>When using the Website, you must not:</p>
{ul('use it in breach of the law or of these Terms;',
    'send unlawful, misleading or offensive content through the contact form;',
    'attempt to gain unauthorised access to the Website, its servers or data;',
    'interfere with its operation, for example by malware or excessive automated requests;',
    'copy its content in bulk by automated means (scraping) without our consent.')}'''),

    ('links', 'Links to third-party websites', '''          <p>The Website links to e-shops, marketplaces and social networks operated by third parties. We do not control these sites and are not responsible for their content, availability or terms of use. Visiting them is at your own risk.</p>'''),

    ('liability', 'Availability and liability', '''          <p>We provide the Website “as is”. We do not guarantee that it will always be available, uninterrupted or free of errors, and we may change, suspend or discontinue it at any time.</p>
          <p>To the extent permitted by law, we are not liable for damage resulting from the use of the Website or from reliance on information published on it. This does not limit any liability that cannot be excluded under applicable law, including mandatory consumer protection rules.</p>'''),

    ('privacy', 'Personal data', '''          <p>How we handle personal data is described in our <a href="privacy.html">Privacy Policy</a>.</p>'''),

    ('changes', 'Changes to these Terms', '''          <p>We may update these Terms from time to time. The current version is always published on this page with the date of its last update. Continued use of the Website after a change means you accept the updated Terms.</p>'''),

    ('law', 'Governing law and disputes', '''          <p>These Terms are governed by the laws of the Czech Republic. Disputes will be resolved by the competent Czech courts. If you are a consumer living in another EU country, you keep the protection given to you by the mandatory laws of your country of residence.</p>'''),

    ('contact', 'Contact', f'''          <p>Questions about these Terms: {EMAIL}.</p>'''),
]

page('privacy.html', 'Privacy Policy',
     'How Myers handles personal data on myershome.eu: what we process, why, who receives it, and your rights.',
     'Legal', 'Privacy Policy',
     'This Privacy Policy explains how we handle personal data when you visit myershome.eu (the “Website”). The Website presents the Myers brand and its products. It does not sell anything, and you can browse it without telling us who you are.',
     privacy)
page('terms.html', 'Terms of Use',
     'The terms that apply when you use the Myers website, myershome.eu.',
     'Legal', 'Terms of Use',
     'These Terms of Use govern your use of the website myershome.eu (the “Website”). By using the Website, you agree to these Terms. If you do not agree, please do not use the Website.',
     terms)
