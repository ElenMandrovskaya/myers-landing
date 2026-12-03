"""Builds privacy.html and terms.html.

Run after tools/render.py — it reuses the header, mobile menu and footer from index.html
so all pages stay in sync.

Text marked with <mark class="todo">…</mark> is a placeholder: replace it with the real
company details, then delete the <mark> tags. Have the final text reviewed by a lawyer.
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
    return re.sub(r'href="#([^"]*)"', lambda m: f'href="index.html#{m.group(1)}"', html)

head = grab(r'<head>.*?</head>')
header = to_home(grab(r'  <header class="header".*?</header>')).replace('class="header"', 'class="header is-scrolled"', 1)
menu = to_home(grab(r'  <div class="mobile-menu".*?\n  </div>'))
footer = grab(r'  <footer class="footer">.*?</footer>')
footer = to_home(footer).replace('href="index.html#top">Back to top', 'href="#top">Back to top')
scripts = grab(r'  <script src="js/main.js[^"]*"></script>\n  <script src="js/cookies.js[^"]*"></script>')

UPDATED = '3 December 2026'
TODO = lambda t: f'<mark class="todo">[{t}]</mark>'
COMPANY = TODO('Company legal name, e.g. Myers s.r.o.')
ID = TODO('Company ID (IČO)')
ADDRESS = TODO('Registered address, Prague, Czech Republic')
EMAIL = '<a href="mailto:info@myers.eu">info@myers.eu</a>'
FORM_SERVICE = TODO('Form service name, e.g. Formspree Inc., USA')


def page(slug, title, description, eyebrow, h1, body_sections):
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


# ---------------------------------------------------------------- Privacy Policy
privacy = [
    ('who', 'Who we are', f'''          <p>This website is operated by {COMPANY}, Company ID {ID}, with its registered office at {ADDRESS} (“<strong>Myers</strong>”, “<strong>we</strong>”, “<strong>us</strong>”). We are the controller of the personal data described in this policy.</p>
          <p>If you have any questions about how we handle your data, write to us at {EMAIL}.</p>'''),

    ('data', 'What data we collect', f'''          <p>We only collect the data we need to answer you and to keep this website running.</p>
          <h3>Data you give us</h3>
          <ul>
            <li><strong>Contact form:</strong> your name, phone number, email address and the message you write.</li>
            <li><strong>Email and Telegram:</strong> the details you choose to share when you write to us directly.</li>
          </ul>
          <h3>Data collected automatically</h3>
          <ul>
            <li><strong>Technical data:</strong> IP address, browser type, device and the time of your visit. Our hosting provider records this in server logs to deliver the site and protect it from abuse.</li>
            <li><strong>Cookie choices:</strong> your consent decision, stored in your browser (see <a href="#cookies">Cookies</a>).</li>
            <li><strong>Analytics and marketing data:</strong> only if you allow it in the cookie settings.</li>
          </ul>
          <p>We do not knowingly collect data from children under 16, and we do not collect special categories of data (such as health data) through this website.</p>'''),

    ('purposes', 'Why we use it and on what legal basis', '''          <div class="legal__table"><table>
            <thead><tr><th>Purpose</th><th>Data</th><th>Legal basis (GDPR)</th></tr></thead>
            <tbody>
              <tr><td>Answering your request and preparing an offer</td><td>Name, phone, email, message</td><td>Steps before a contract at your request — Art. 6(1)(b); our legitimate interest in replying — Art. 6(1)(f)</td></tr>
              <tr><td>Running and securing the website</td><td>Technical data, server logs</td><td>Legitimate interest — Art. 6(1)(f)</td></tr>
              <tr><td>Remembering your cookie choice</td><td>Consent record</td><td>Legal obligation — Art. 6(1)(c)</td></tr>
              <tr><td>Website analytics</td><td>Usage data, pseudonymous identifiers</td><td>Your consent — Art. 6(1)(a)</td></tr>
              <tr><td>Marketing measurement and ads</td><td>Usage data, advertising identifiers</td><td>Your consent — Art. 6(1)(a)</td></tr>
            </tbody>
          </table></div>
          <p>You can withdraw your consent at any time in the <button type="button" class="footer__link-btn" style="color:var(--gold);text-decoration:underline;text-underline-offset:3px" data-cookie-settings>cookie settings</button>. This does not affect processing that took place before you withdrew it.</p>'''),

    ('sharing', 'Who we share it with', f'''          <p>We never sell your data. We share it only with service providers that help us run this website and answer you, and only as much as they need:</p>
          <ul>
            <li><strong>Website hosting:</strong> GitHub, Inc. (GitHub Pages), USA — delivers the website and keeps server logs. {TODO('Update if the hosting changes')}</li>
            <li><strong>Contact form processing:</strong> {FORM_SERVICE} — receives form submissions and forwards them to us.</li>
            <li><strong>Analytics and marketing tools:</strong> {TODO('List tools here once added, e.g. Google Analytics 4, Meta Pixel')} — only with your consent.</li>
          </ul>
          <p>Some of these providers are based outside the European Economic Area. Where this is the case, the transfer is covered by the EU–US Data Privacy Framework or by the European Commission’s Standard Contractual Clauses.</p>
          <p>We may also disclose data where the law requires it, for example to public authorities.</p>'''),

    ('retention', 'How long we keep it', '''          <ul>
            <li><strong>Enquiries:</strong> for as long as needed to handle your request, and then for up to 3 years in case of follow-up questions, unless a longer period is required by law (for example, accounting records if you become a customer).</li>
            <li><strong>Server logs:</strong> according to the hosting provider’s retention, usually no longer than 90 days.</li>
            <li><strong>Cookie choice:</strong> 12 months, after which we ask you again.</li>
            <li><strong>Analytics data:</strong> up to 14 months.</li>
          </ul>'''),

    ('rights', 'Your rights', f'''          <p>Under the GDPR you have the right to:</p>
          <ul>
            <li>access the personal data we hold about you;</li>
            <li>have inaccurate data corrected;</li>
            <li>have your data deleted;</li>
            <li>restrict how we process it;</li>
            <li>receive your data in a portable format;</li>
            <li>object to processing based on our legitimate interest;</li>
            <li>withdraw your consent at any time.</li>
          </ul>
          <p>To use any of these rights, write to {EMAIL}. We will reply within one month.</p>
          <p>You can also lodge a complaint with the Czech supervisory authority — the Office for Personal Data Protection (Úřad pro ochranu osobních údajů), Pplk. Sochora 27, 170 00 Prague 7, <a href="https://uoou.gov.cz" target="_blank" rel="noopener">uoou.gov.cz</a> — or with the authority in your country of residence.</p>'''),

    ('cookies', 'Cookies', '''          <p>Cookies and similar technologies (such as local storage) are small pieces of data saved in your browser. We use them in three categories:</p>
          <div class="legal__table"><table>
            <thead><tr><th>Category</th><th>What it does</th><th>Active</th></tr></thead>
            <tbody>
              <tr><td><strong>Essential</strong></td><td>Remembers your cookie choice (<code>myers-consent</code> in local storage, 12 months). The site needs this to work as you expect.</td><td>Always</td></tr>
              <tr><td><strong>Analytics</strong></td><td>Helps us understand which pages are visited and how the site performs.</td><td>Only with your consent</td></tr>
              <tr><td><strong>Marketing</strong></td><td>Measures our campaigns and lets us show relevant Myers ads on other platforms.</td><td>Only with your consent</td></tr>
            </tbody>
          </table></div>
          <p>At the moment this website does not use any analytics or marketing tools. If we add them, we will list them here and they will only run after you agree.</p>
          <p>You can change your choice at any time:</p>
          <p class="legal__cta"><button type="button" class="btn btn--ghost btn--sm" data-cookie-settings>Open cookie settings</button></p>
          <p>You can also block or delete cookies in your browser settings. Blocking essential storage means we will ask for your choice on every visit.</p>'''),

    ('changes', 'Changes to this policy', '''          <p>We may update this policy when our website or the law changes. The date at the top shows when it was last updated. If the changes are significant, we will let you know on the website.</p>'''),

    ('contact', 'Contact', f'''          <p>{COMPANY}<br>{ADDRESS}<br>Email: {EMAIL}</p>'''),
]

# ---------------------------------------------------------------- Terms of Use
terms = [
    ('about', 'About these terms', f'''          <p>These Terms of Use apply to your use of the Myers website (the “<strong>website</strong>”), operated by {COMPANY}, Company ID {ID}, with its registered office at {ADDRESS} (“<strong>Myers</strong>”, “<strong>we</strong>”, “<strong>us</strong>”).</p>
          <p>By using the website you agree to these terms. If you do not agree, please do not use the website.</p>'''),

    ('info', 'Information on the website', '''          <p>The website presents Myers products and solutions for security, smart home, pet care and energy. We take care to keep the information accurate and up to date, but:</p>
          <ul>
            <li>product images, renders and videos are illustrative, and the actual product may look slightly different;</li>
            <li>specifications, features and availability may change without notice;</li>
            <li>some features depend on your installation, internet connection, compatible devices and the Myers Home app.</li>
          </ul>
          <p>Nothing on the website is a binding offer. A contract is only made when we confirm an order or sign an agreement with you.</p>'''),

    ('products', 'Products, warranty and support', '''          <p>Terms of sale, warranty and returns are set out in the documents you receive when you buy a Myers product, in the product documentation, or by the retailer you bought from. Statutory consumer rights are not affected.</p>
          <p>The warranty period of up to 3 years depends on the product and the place of purchase. Please check your product documentation for the exact terms.</p>'''),

    ('app', 'The Myers Home app', '''          <p>The Myers Home app is downloaded from the Apple App Store or Google Play and is subject to its own terms and privacy policy, which you accept when you install it. These Terms of Use cover only this website.</p>'''),

    ('use', 'Acceptable use', '''          <p>When using the website, you agree not to:</p>
          <ul>
            <li>break the law or infringe the rights of others;</li>
            <li>try to gain unauthorised access to the website, its servers or connected systems;</li>
            <li>send spam, malware or misleading information through the contact form;</li>
            <li>copy large parts of the website by automated means without our permission.</li>
          </ul>'''),

    ('ip', 'Intellectual property', '''          <p>All content on the website — including the Myers name and logo, texts, photos, videos, graphics and design — belongs to Myers or our partners and is protected by copyright and trademark law.</p>
          <p>You may view the website and share links to it. Any other use, such as copying, editing or publishing the content, requires our prior written consent.</p>'''),

    ('links', 'Links to other websites', '''          <p>The website contains links to third-party services, such as the App Store, Google Play and Telegram. We are not responsible for their content or for how they handle your data. Please read their own terms and privacy policies.</p>'''),

    ('liability', 'Limitation of liability', '''          <p>We provide the website “as is” and do not guarantee that it will always be available, uninterrupted or error-free.</p>
          <p>To the extent permitted by law, we are not liable for damage resulting from the use of the website or from relying on the information on it. This does not limit liability that cannot be excluded by law, including liability towards consumers.</p>'''),

    ('privacy', 'Privacy', '''          <p>How we handle your personal data is described in our <a href="privacy.html">Privacy Policy</a>.</p>'''),

    ('law', 'Governing law and disputes', '''          <p>These terms are governed by the laws of the Czech Republic. Disputes will be resolved by the competent courts of the Czech Republic, unless mandatory consumer protection law in your country provides otherwise.</p>
          <p>Consumers may also use out-of-court dispute resolution through the Czech Trade Inspection Authority (Česká obchodní inspekce, <a href="https://adr.coi.cz" target="_blank" rel="noopener">adr.coi.cz</a>).</p>'''),

    ('changes', 'Changes to these terms', '''          <p>We may update these terms from time to time. The current version is always available on this page, with the date of the last update at the top.</p>'''),

    ('contact', 'Contact', f'''          <p>{COMPANY}<br>{ADDRESS}<br>Email: {EMAIL}</p>'''),
]

page('privacy.html', 'Privacy Policy',
     'How Myers collects, uses and protects your personal data, and how we use cookies.',
     'Legal', 'Privacy Policy', privacy)
page('terms.html', 'Terms of Use',
     'The terms that apply when you use the Myers website.',
     'Legal', 'Terms of Use', terms)
