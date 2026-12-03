#!/usr/bin/env python3
"""One-off converter: Webflow export (live HTML+CSS) -> static site. Run from repo root."""
import re, os, sys, urllib.request, urllib.parse, zipfile, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
html = open('/tmp/live.html', encoding='utf-8').read()
css = open('/tmp/live.css', encoding='utf-8').read()
IMG = os.path.join(ROOT, 'img')
os.makedirs(IMG, exist_ok=True)

# 1. slide backgrounds from the renamed archive
with zipfile.ZipFile(os.path.expanduser('~/Downloads/myers-banners-v3.zip')) as z:
    z.extractall(IMG)

CDN = re.compile(r"https://cdn\.prod\.website-files\.com/[0-9a-f]{24}/([^\"'\s]+)")
done = {}
def localize(m):
    url = m.group(0)
    if url in done: return done[url]
    fn = urllib.parse.unquote(m.group(1))
    fn = re.sub(r'^[0-9a-f]{24}_', '', fn)
    fn = re.sub(r'[^A-Za-z0-9._-]+', '-', fn).strip('-').lower()
    dest = os.path.join(IMG, fn)
    if not os.path.exists(dest):
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        try:
            with urllib.request.urlopen(req) as r, open(dest, 'wb') as f: f.write(r.read())
        except Exception as e:
            print('FAILED', url, e)
    done[url] = fn
    return fn

body = html[html.find('<body'):]

# 2. slide bg pairs -> <picture>
pair = re.compile(r'<img src="[^"]*?_((?:[a-z-]+)-(\d)-desktop)\.jpg"[^>]*class="slide_bg"/><img [^>]*class="slide-bg-mob"/>')
def pic(m):
    name = m.group(1).replace('-desktop','')
    n = m.group(2)
    base = name[:-2]  # strip "-N"
    return (f'<picture class="slide_bg"><source media="(max-width: 991px)" srcset="img/{base}-m-{n}.jpg">'
            f'<img src="img/{base}-d-{n}.jpg" alt="" loading="lazy"></picture>')
body, n = pair.subn(pic, body)
print('slide pictures:', n)

# typo fixes from the Webflow copy
for a,c in [('systemwith','system with'),('monitoringand','monitoring and'),('Recieve','Receive'),('trough a','through a')]:
    body = body.replace(a,c)
# 3. clean
body = re.sub(r'<script.*?</script>', '', body, flags=re.S)
body = re.sub(r' (srcset|sizes|data-w-id|data-wf-[a-z-]+|data-turnstile-sitekey|data-wf-turnstile-reset|id="w-node-[^"]*")="[^"]*"', '', body)
body = re.sub(r' id="w-node-[^"]*"', '', body)
body = re.sub(r' width="Auto"', '', body)
body = body.replace('class="slide-bg-mob"', 'class="slide-bg-mob"')
# video: plain youtube embed
# video: own film instead of YouTube (click to play)
body = re.sub(r'<section class="vid">.*?</section>',
  '<section class="vid brand-video">'
  '<video id="brand-video" src="media/myers-film.mp4" poster="media/myers-film-poster.jpg" playsinline preload="none"></video>'
  '<button type="button" class="brand-video_play" aria-label="Play video">'
  '<span class="brand-video_icon"></span>'
  '<span class="brand-video_caption">Where comfort meets intelligence <em>0:37</em></span>'
  '</button></section>', body, flags=re.S)
# form
body = re.sub(r'<form id="email-form"[^>]*>', '<form id="email-form" action="FORM_ENDPOINT" method="post">', body)
body = body.replace('data-wait="Please wait..."', '')
# lottie
body = re.sub(r'(<div class="arrow-line-01---1")[^>]*>', r'\1 id="arrow-lottie" data-src="img/arrow-line.json">', body)
body = body.replace('https://cdn.prod.website-files.com/69e77d7fc44b19ab4ef6bc26/69ea00ae12778764725ebf1b_1827a5177ae14f18a127f48510bda1de.json','')
# arrow json
lj = 'https://cdn.prod.website-files.com/69e77d7fc44b19ab4ef6bc26/69ea00ae12778764725ebf1b_1827a5177ae14f18a127f48510bda1de.json'
urllib.request.urlretrieve(lj, os.path.join(IMG, 'arrow-line.json'))
# remaining cdn assets -> img/
body = CDN.sub(lambda m: 'img/' + localize(m), body)
css = CDN.sub(lambda m: '../img/' + localize(m), css)
css = css.replace('url("https://d3e54v103j8qbb.cloudfront.net/img/background-image.svg")', 'none')
body = body.replace('</body></html>', '')

head = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Myers</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Myers: smart home, security, smart pet care and power solutions.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:ital,wght@0,100..900;1,100..900&family=Inter:wght@400;600;800&family=Oswald:wght@200..700&display=swap" rel="stylesheet">
<link rel="icon" type="image/png" href="img/myers.png">
<link rel="stylesheet" href="css/webflow-export.css">
<link rel="stylesheet" href="css/site.css">
</head>
'''
tail = '''<script src="https://cdnjs.cloudflare.com/ajax/libs/bodymovin/5.12.2/lottie.min.js"></script>
<script src="js/site.js"></script>
</body>
</html>
'''
open(os.path.join(ROOT, 'legacy.html'), 'w', encoding='utf-8').write(head + body + tail)
open(os.path.join(ROOT, 'css', 'webflow-export.css'), 'w', encoding='utf-8').write(css)
print('assets:', len(done))
