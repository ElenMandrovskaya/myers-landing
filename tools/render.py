import os
import json, re, html as H
C = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'content.json')))

# --- copy fixes from the Webflow version ---
fix = {
 'heathy': 'healthy', 'at home or no the go': 'at home or on the go', ' - ': ' — ',
}
pet3 = ['Fresh Flowing Water', 'Multi-Layer Filtration', 'Ultra Quiet', 'Safe for Your Pet']
C['pet']['slides'][2]['features'] = pet3
C['home']['slides'][0]['title'] = 'Your home.<br><em>Fully connected.</em>'
C['home']['slides'][1]['title'] = 'Perfect temperature,<br><em>always.</em>'
C['power']['slides'][2]['title'] = 'Portable power<br><em>for what matters most.</em>'
C['security']['slides'][3]['title'] = 'Control everything.<br><em>From anywhere.</em>'
C['power']['slides'][0]['title'] = 'Smart charging<br><em>for your electric life.</em>'
C['power']['slides'][1]['title'] = 'Solar energy<br><em>wherever you go.</em>'
C['power']['slides'][3]['title'] = 'Light up<br><em>your world.</em>'
C['home']['slides'][2]['title'] = 'Control <em>light</em><br>and <em>energy.</em>'
C['home']['slides'][2]['sub'] = 'Manage lighting and power devices effortlessly with smart switches and automation.'

ICON = {
 'high resolution': 'aperture', '24/7 monitoring': 'clock', 'remote access': 'smartphone', 'poe technology': 'cable',
 'wide viewing angle': 'scan-eye', 'smart motion detection': 'radar', 'instant alerts': 'bell-ring',
 'live & recorded video': 'video', 'control anywhere': 'smartphone', 'one system': 'network', 'remote control': 'smartphone',
 'secure & reliable': 'shield-check', 'precise temperature control': 'thermometer', 'wi-fi connection': 'wifi',
 'energy efficient': 'leaf', 'smart lighting': 'lightbulb', 'energy management': 'plug-zap', 'safe & reliable': 'shield-check',
 'curtain control': 'blinds', 'smart automation': 'workflow', 'schedules & routines': 'calendar-clock',
 'live view': 'cctv', 'smart alerts': 'bell', 'peace of mind': 'heart', 'self cleaning': 'sparkles', 'odor control': 'wind',
 'smart stats': 'activity', 'safe for your pet': 'paw-print', 'fresh flowing water': 'droplets', 'multi-layer filtration': 'filter',
 'ultra quiet': 'volume-x', 'schedule meals': 'calendar-clock', 'adjust portions': 'sliders-horizontal', 'reliable & safe': 'shield-check',
 'smart app control': 'smartphone', 'fast charging': 'zap', 'built for everyday': 'refresh-cw', 'captures more sunlight': 'sun',
 'foldable & portable': 'fold-horizontal', 'durable & reliable': 'shield-check', 'clean energy': 'leaf',
 'high capacity power': 'battery-full', 'built to protect': 'shield', 'travel friendly': 'luggage', 'solar powered': 'sun',
 'bright & efficient': 'lightbulb', 'weather resistant': 'cloud-rain',
}

SECTIONS = [
 ('security', '01', 'Security', 'Your home.<br><em>Always protected.</em>',
  'Cameras, sensors and alerts work as one quiet system in the background. See everything, get notified instantly and stay in control from a single app.',
  'security-life', 'Protect what matters most'),
 ('home', '02', 'Smart Home', 'A home that<br><em>adapts to you.</em>',
  'Lighting, climate, curtains and devices in one ecosystem that follows your rhythm. Automate the routine and control everything with a single touch, or none at all.',
  'home-life', 'Smarter living starts here'),
 ('pet', '03', 'Smart Pet Care', 'Care that feels like<br><em>you’re always there.</em>',
  'Feeding, hydration, cleaning and live view, managed from one app. Your pets stay safe, fed and happy, even when you’re away.',
  'pet-life', 'Care beyond presence'),
 ('power', '04', 'Myers Power', 'Energy.<br><em>Wherever life takes you.</em>',
  'EV charging, portable power and solar, designed as one energy ecosystem. At home, outdoors or on the move, you stay powered and in control.',
  'power-life', 'Energy you can rely on'),
]

def tab_label(title):
    first = re.split(r'<br\s*/?>', title)[0]
    return re.sub(r'<[^>]+>', '', first).strip().rstrip('.,')

import os, re as _re
_ICONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icons')

def _svg(name, cls=''):
    """Inline Lucide icon (files in tools/icons come from lucide-static 0.460.0, ISC license)."""
    raw = open(os.path.join(_ICONS, name + '.svg'), encoding='utf-8').read()
    body = _re.search(r'<svg[^>]*>(.*)</svg>', raw, _re.S).group(1)
    body = _re.sub(r'\s*\n\s*', '', body.strip())
    c = ('lucide ' + cls).strip()
    return ('<svg class="%s" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" '
            'stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>') % (c, body)

def icon(name, cls=''):
    return _svg(name, cls)

def slides_html(sid, slides):
    n = len(slides)
    out = []
    for i, s in enumerate(slides):
        d = s['img']; m = d.replace('-d-', '-m-')
        sub = s['sub']
        for a, b in fix.items(): sub = sub.replace(a, b)
        feats = ''.join(
            f'<li class="feature"><span class="feature__icon">{icon(ICON.get(f.lower(), "circle"))}</span>'
            f'<span class="feature__label">{H.escape(f)}</span></li>' for f in s['features'])
        out.append(f'''
          <article class="slide{' is-active' if i == 0 else ''}" aria-roledescription="slide" aria-label="{i+1} of {n}">
            <picture class="slide__bg">
              <img src="img/slides/{d}.webp" alt="" loading="{'eager' if (i == 0 and sid == 'security') else 'lazy'}" decoding="async">
            </picture>
            <div class="slide__content">
              <p class="slide__index"><b>{i+1:02d}</b> / {n:02d}</p>
              <h3 class="slide__title">{s['title']}</h3>
              <p class="slide__text">{H.escape(sub)}</p>
              <ul class="features" role="list">{feats}</ul>
            </div>
          </article>''')
    tabs = ''.join(
        f'<button class="tab{" is-active" if i == 0 else ""}" type="button" aria-label="Slide {i+1}: {H.escape(tab_label(s["title"]))}">'
        f'<span class="tab__line"><i></i></span><span class="tab__label">{H.escape(tab_label(s["title"]))}</span></button>'
        for i, s in enumerate(slides))
    return ''.join(out), tabs

cards = ''.join(f'''
        <a class="card" href="#{sid}" data-reveal style="--d:{i*0.08:.2f}s">
          <picture class="card__pic">{('<source media="(max-width: 1199px)" srcset="img/cards/%s-m.webp?v=4">' % img) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'img', 'cards', img + '-m.webp')) else ''}
            <img class="card__img" src="img/cards/{img}.webp?v=4" alt="" loading="lazy" decoding="async">
          </picture>
          <span class="card__num">{num}</span>
          <span class="card__arrow">{icon('arrow-up-right')}</span>
          <h3 class="card__title">{name}</h3>
          <p class="card__text">{tag}</p>
        </a>''' for i, (sid, num, name, h2, p, img, tag) in enumerate(SECTIONS))

cats = ''
for sid, num, name, h2, p, img, tag in SECTIONS:
    sl, tabs = slides_html(sid, C[sid]['slides'])
    cats += f'''
    <section class="cat" id="{sid}" aria-labelledby="{sid}-title">
      <div class="container">
        <div class="section-head">
          <div data-reveal>
            <span class="eyebrow">{num} — {name}</span>
            <h2 class="h2" id="{sid}-title">{h2}</h2>
          </div>
          <div class="section-head__side" data-reveal style="--d:.12s">
            <p class="lead">{p}</p>
            <a class="link-arrow" href="#contact">Talk to an expert {icon('arrow-right')}</a>
          </div>
        </div>
      </div>
      <div class="slider" data-slider data-reveal>
        <div class="slider__viewport">
          <div class="slider__track" aria-live="polite">{sl}
          </div>
        </div>
        <div class="container slider__bar">
          <div class="tabs" role="tablist">{tabs}</div>
          <div class="arrows">
            <button class="arrow" type="button" data-prev aria-label="Previous slide">{icon('arrow-left')}</button>
            <button class="arrow" type="button" data-next aria-label="Next slide">{icon('arrow-right')}</button>
          </div>
        </div>
      </div>
    </section>'''

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Myers — Smart home, security & energy</title>
  <meta name="description" content="Myers brings security, smart home, pet care and power into one quiet, intelligent ecosystem. Where comfort meets intelligence.">
  <meta name="theme-color" content="#060709">
  <!--SEO-->
  <meta property="og:title" content="Myers — Where comfort meets intelligence">
  <meta property="og:description" content="Security, comfort and energy in one intelligent system.">
  <meta name="robots" content="noindex, nofollow">
  <meta property="og:type" content="website">
  <meta property="og:image" content="https://elenmandrovskaya.github.io/myers-landing/media/og-image.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="https://elenmandrovskaya.github.io/myers-landing/media/og-image.jpg">
  <link rel="icon" href="favicon.ico?v=2" sizes="48x48">
  <link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png?v=2">
  <link rel="icon" type="image/png" sizes="192x192" href="favicon-192.png?v=2">
  <link rel="apple-touch-icon" href="apple-touch-icon.png?v=2">
  <link rel="preload" href="fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="fonts/inter-tight-latin.woff2" as="font" type="font/woff2" crossorigin>
  
  <link rel="stylesheet" href="css/main.css?v=23">
  <script>document.documentElement.classList.add('js')</script>
</head>
<body>

  <header class="header" id="top">
    <div class="container header__inner">
      <a class="header__logo" href="#top" aria-label="Myers home"><img src="img/group-24.svg" alt="Myers" width="130" height="36"></a>
      <nav class="nav" aria-label="Main">
        <a href="#security">Security</a>
        <a href="#home">Smart Home</a>
        <a href="#pet">Smart Pet Care</a>
        <a href="#power">Myers Power</a>
        <a href="#app">App</a>
      </nav>
      <a class="btn btn--ghost btn--sm header__cta" href="#contact">Get in touch</a>
      <!--LANG-->
      <button class="burger" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="mobile-menu"><span></span><span></span></button>
    </div>
  </header>

  <div class="mobile-menu" id="mobile-menu">
    <a class="mobile-menu__link" href="#security">Security</a>
    <a class="mobile-menu__link" href="#home">Smart Home</a>
    <a class="mobile-menu__link" href="#pet">Smart Pet Care</a>
    <a class="mobile-menu__link" href="#power">Myers Power</a>
    <a class="mobile-menu__link" href="#app">App</a>
    <a class="btn btn--gold" href="#contact">Get in touch {icon('arrow-right')}</a>
    <!--LANG-M-->
  </div>

  <main>
    <!-- Hero -->
    <section class="hero" aria-label="Intro">
      <div class="hero__media">
        <picture>
          <source media="(max-width: 767px)" srcset="img/living-panel-m.webp">
          <img class="hero__poster" src="img/living-panel.webp" alt="" fetchpriority="high">
        </picture>
      </div>
      <div class="container hero__content">
        <span class="hero__badge" data-reveal><i></i>Smart home · Security · Energy</span>
        <h1 class="h1 hero__title" data-reveal style="--d:.08s">Technology that lets you <em>live.</em></h1>
        <p class="lead hero__lead" data-reveal style="--d:.16s">Security, comfort and energy in one quiet, intelligent system — designed around the way you live.</p>
        <div class="hero__actions" data-reveal style="--d:.24s">
          <a class="btn btn--gold" href="#solutions">Explore solutions {icon('arrow-right')}</a>
        </div>
        <div class="hero__facts" data-reveal style="--d:.32s">
          <span class="hero__fact">{icon('badge-check')}Up to 3-year warranty</span>
          <span class="hero__fact">{icon('smartphone')}One app for everything</span>
          <span class="hero__fact">{icon('headset')}Friendly expert support</span>
          <span class="hero__scroll"><span></span>Scroll</span>
        </div>
      </div>
    </section>

    <!-- Statement -->
    <section class="statement">
      <div class="container">
        <span class="eyebrow" data-reveal>Where comfort meets intelligence</span>
        <p class="statement__text" data-words style="margin-top:32px">We design smart home solutions that make life <span class="gold">safer</span>, <span class="gold">easier</span> and <span class="gold">more comfortable</span>. Peace of mind. Every day.</p>
      </div>
    </section>

    <!-- Solutions -->
    <section class="section" id="solutions" style="padding-top:0" aria-labelledby="solutions-title">
      <div class="container">
        <div class="section-head">
          <div data-reveal>
            <span class="eyebrow">Solutions</span>
            <h2 class="h2" id="solutions-title">Four systems.<br><span class="dim">One intelligent home.</span></h2>
          </div>
          <div class="section-head__side" data-reveal style="--d:.12s">
            <p class="lead">Start with what matters most to you today, and grow into a fully connected home at your own pace. Every Myers product speaks the same language.</p>
          </div>
        </div>
        <div class="bento">{cards}
        </div>
      </div>
    </section>
{cats}

    <!-- App -->
    <section class="section" id="app" aria-labelledby="app-title">
      <div class="container app">
        <div>
          <div data-reveal>
            <span class="eyebrow">Myers Home App</span>
            <h2 class="h2" id="app-title" style="margin-top:22px">One app.<br><em>Your whole home.</em></h2>
            <p class="lead" style="margin-top:24px;max-width:480px">Cameras, climate, lights, pets and power — all in one beautifully simple app. Wherever you are.</p>
          </div>
          <ul class="app__list" role="list" data-reveal style="--d:.1s">
            <li>{icon('cctv')}<div><b>Live view & recordings</b><span>Crystal-clear video from every camera, any time.</span></div></li>
            <li>{icon('bell-ring')}<div><b>Instant alerts</b><span>Know what’s happening the moment it happens.</span></div></li>
            <li>{icon('workflow')}<div><b>Scenes & automations</b><span>Morning, away, night — one tap, or none at all.</span></div></li>
            <li>{icon('plug-zap')}<div><b>Energy at a glance</b><span>See consumption and control devices remotely.</span></div></li>
          </ul>
          <div class="app__stores" data-reveal style="--d:.2s">
            <a class="store" href="https://apps.apple.com/app/myers-home/id6448231744" target="_blank" rel="noopener" aria-label="Download Myers Home on the App Store"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.71 19.5c-.83 1.24-1.71 2.45-3.05 2.47-1.34.03-1.77-.79-3.29-.79-1.53 0-2 .77-3.27.82-1.31.05-2.3-1.32-3.14-2.53C4.25 17 2.94 12.45 4.7 9.39c.87-1.52 2.43-2.48 4.12-2.51 1.28-.02 2.5.87 3.29.87.78 0 2.26-1.07 3.81-.91.65.03 2.47.26 3.64 1.98-.09.06-2.17 1.28-2.15 3.81.03 3.02 2.65 4.03 2.68 4.04-.03.07-.42 1.44-1.38 2.83M13 3.5c.73-.83 1.94-1.46 2.94-1.5.13 1.17-.34 2.35-1.04 3.19-.69.85-1.83 1.51-2.95 1.42-.15-1.15.41-2.35 1.05-3.11z"/></svg><span><small>Download on the</small><strong>App Store</strong></span></a>
            <a class="store" href="https://play.google.com/store/apps/details?id=com.partizan.doorbell" target="_blank" rel="noopener" aria-label="Get Myers Home on Google Play"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M3.6 1.8a1.6 1.6 0 0 0-.4 1.2v18c0 .5.1.9.4 1.2L13.8 12 3.6 1.8zm10.9 10.9 2.8 2.8-11.8 6.7c-.4.2-.8.3-1.1.2l10.1-9.7zm0-1.4L4.4 1.6c.3-.1.7 0 1.1.2l11.8 6.7-2.8 2.8zm3.9-2.2 3.1 1.8c1.1.6 1.1 1.7 0 2.3l-3.1 1.8-3-3 3-2.9z"/></svg><span><small>Get it on</small><strong>Google Play</strong></span></a>
          </div>
        </div>
        <div class="app__visual" data-reveal style="--d:.15s">
          <div class="app__glow"></div>
          <img src="media/app-visual.webp" alt="A man controlling his smart home from the Myers app" loading="lazy" decoding="async">
          <div class="app__chip">
            <span class="app__chip-icon">{icon('shield-check')}</span>
            <div><b>All systems secure</b><span>4 cameras online · Motion alerts on</span></div>
          </div>
        </div>
      </div>
    </section>

    <!-- Why Myers: full-width second hero -->
    <section class="why" id="why" aria-labelledby="why-title">
      <picture class="why__bg">
        <img src="media/hero-poster.webp" alt="" loading="lazy" decoding="async">
      </picture>
      <video class="why__video" muted playsinline loop preload="none" data-src="media/hero-film.mp4?v=2" data-src-m="media/hero-film-m.mp4?v=1" aria-hidden="true"></video>
      <div class="container why__inner">
        <div class="why__head" data-reveal>
          <span class="eyebrow">Why Myers</span>
          <h2 class="h2" id="why-title">Built for the way<br><em>you live.</em></h2>
        </div>
        <ul class="why__grid" role="list">
          <li class="why__card why__card--warranty" data-reveal>
            <span class="why__big">3</span>
            <div><h3>Up to 3-year warranty</h3><p>Long-term protection for your smart home, with friendly customer support.</p></div>
          </li>
          <li class="why__card" data-reveal style="--d:.06s"><span class="why__icon">{icon('layers')}</span><h3>One ecosystem</h3><p>Security, comfort, energy and control in perfect harmony.</p></li>
          <li class="why__card" data-reveal style="--d:.12s"><span class="why__icon">{icon('smartphone')}</span><h3>Remote control</h3><p>Instant access to your home from anywhere, effortlessly.</p></li>
          <li class="why__card" data-reveal style="--d:.18s"><span class="why__icon">{icon('sofa')}</span><h3>Everyday comfort</h3><p>Smart automation tailored to your lifestyle.</p></li>
          <li class="why__card" data-reveal style="--d:.24s"><span class="why__icon">{icon('shield-check')}</span><h3>Reliable protection</h3><p>Keeps your home, family and property safe.</p></li>
        </ul>
      </div>
    </section>

    <!-- Contact -->
    <section class="section" id="contact" aria-labelledby="contact-title">
      <div class="container contact">
        <div data-reveal>
          <span class="eyebrow">Contact</span>
          <h2 class="h2" id="contact-title" style="margin-top:22px">Let’s design<br><em>your smart home.</em></h2>
          <p class="lead" style="margin-top:24px;max-width:440px">Tell us about your space and what matters to you. Our team will get back to you with a tailored proposal.</p>
          <div class="contact__details">
            <a class="contact__row" href="mailto:info@myershome.eu">{icon('mail')}info@myershome.eu</a>
            <a class="contact__row" href="#open-chat">{icon('message-circle')}Support chat</a>
            <span class="contact__row">{icon('map-pin')}Prague, Czech Republic</span>
          </div>
        </div>
        <form class="form" id="contact-form" action="https://my.partizancloud.com/access/f12cc57c-3d68-47e8-be7b-f5ad28cac4c2/sendEshopFeedback" method="post" data-eshop="myers" data-reveal style="--d:.12s" novalidate
              data-msg-invalid="Please enter your name and a valid email."
              data-msg-consent="Please confirm your consent to the processing of your personal data."
              data-msg-ok="Thank you! We’ve received your request and will be in touch soon."
              data-msg-error="Something went wrong. Please try again or email info@myershome.eu.">
          <input type="hidden" name="language" value="en">
          <div class="hp" aria-hidden="true"><input type="text" name="hp_contact" tabindex="-1" autocomplete="off"></div>
          <div class="field"><label for="f-name">Name</label><input id="f-name" name="name" autocomplete="name" required></div>
          <div class="field"><label for="f-phone">Phone</label><input id="f-phone" name="phone" type="tel" autocomplete="tel"></div>
          <div class="field field--full"><label for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email" required></div>
          <div class="field field--full"><label for="f-msg">How can we help?</label><textarea id="f-msg" name="message" placeholder="Home size, systems you’re interested in, timing…"></textarea></div>
          <div class="field--full field--check"><label class="check" for="f-consent"><input id="f-consent" name="consent" type="checkbox" value="yes" required><span>I agree to the processing of my personal data to handle my request, as described in the <a href="privacy.html">Privacy Policy</a>.</span></label></div>
          <div class="form__status" role="status" aria-live="polite"></div>
          <div class="form__foot">
            <p class="form__note">We use your details only to reply to your request. You can withdraw your consent at any time by writing to info@myershome.eu.</p>
            <button class="btn btn--gold" type="submit">Send request {icon('send')}</button>
          </div>
        </form>
      </div>
    </section>
  </main>

  <footer class="footer">
    <div class="container">
      <div class="footer__top">
        <div class="footer__brand">
          <img src="img/group-24.svg" alt="Myers" width="160" height="44">
          <p>Where comfort meets intelligence.</p>
        </div>
        <div>
          <h4>Solutions</h4>
          <ul role="list">
            <li><a href="#security">Security</a></li>
            <li><a href="#home">Smart Home</a></li>
            <li><a href="#pet">Smart Pet Care</a></li>
            <li><a href="#power">Myers Power</a></li>
          </ul>
        </div>
        <div>
          <h4>Support</h4>
          <ul role="list">
            <li><a href="#open-chat">Contact support</a></li>
            <li><a href="https://apps.apple.com/app/myers-home/id6448231744" target="_blank" rel="noopener">Myers Home for iOS</a></li>
            <li><a href="https://play.google.com/store/apps/details?id=com.partizan.doorbell" target="_blank" rel="noopener">Myers Home for Android</a></li>
          </ul>
        </div>
        <div>
          <h4>Contact</h4>
          <ul role="list">
            <li><a href="mailto:info@myershome.eu">info@myershome.eu</a></li>
            <li><a href="#contact">Contact form</a></li>
            <li><span style="color:var(--muted);font-size:15px;line-height:1.6">Křesomyslova 384/17,<br>140 00 Prague 4 – Nusle,<br>Czech Republic</span></li>
          </ul>
        </div>
      </div>
      <div class="footer__bottom">
        <span>© <span data-year>2026</span> Myers. All rights reserved.</span>
        <nav aria-label="Legal"><a href="privacy.html">Privacy Policy</a><a href="terms.html">Terms of Use</a><button type="button" class="footer__link-btn" data-cookie-settings>Cookie settings</button><a href="#top">Back to top ↑</a></nav>
      </div>
    </div>
  </footer>


  <script src="js/main.js?v=11"></script>
  <script src="js/cookies.js?v=2"></script>
  <script src="https://support.partizan.global/widget-loader.js" data-widget-id="3" async></script>
</body>
</html>
'''
open('index.html', 'w', encoding='utf-8').write(page)
print('ok', len(page))
