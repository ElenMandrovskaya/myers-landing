#!/usr/bin/env python3
"""Builds the translated copies of the site.

Pipeline (run from the repo root):
    python3 tools/render.py && python3 tools/legal.py && python3 tools/i18n.py

render.py and legal.py write the English pages (index.html, privacy.html, terms.html).
This script then
  * finds every translatable string in them (text, aria-labels, alt text, meta descriptions…),
  * looks each one up in tools/i18n/<lang>.json  (key = the English string exactly as it appears in the HTML),
  * writes cs/*.html and de/*.html, and finalises the English pages
    (language switcher, canonical + hreflang links, <html lang>).

Commands:
    python3 tools/i18n.py            build everything
    python3 tools/i18n.py --keys     rewrite tools/i18n/_keys.json (all English strings, in page order)
    python3 tools/i18n.py --check    list missing / broken translations and exit

A missing translation falls back to English, so the site never breaks; --check shows what is left.
To add a language: add it to LANGS, create tools/i18n/<code>.json, run the script.
"""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
I18N = ROOT / 'tools' / 'i18n'
SITE = 'https://elenmandrovskaya.github.io/myers-landing/'   # change when the real domain is known
PAGES = ['index.html', 'privacy.html', 'terms.html']

LANGS = {            # code: (switcher label, name, og:locale, label for the switcher group)
    'en': ('EN', 'English', 'en_US', 'Language'),
    'cs': ('CS', 'Čeština', 'cs_CZ', 'Jazyk'),
    'de': ('DE', 'Deutsch', 'de_DE', 'Sprache'),
}

VOID = {'br', 'img', 'input', 'meta', 'link', 'source', 'hr', 'area', 'base', 'col', 'embed', 'param', 'track', 'wbr'}
INLINE = {'em', 'br', 'a', 'mark', 'strong', 'b', 'i', 'span', 'small', 'code', 'sup', 'sub', 'u'}
SKIP = {'script', 'style', 'svg', 'template'}
ATTRS = ('aria-label', 'alt', 'placeholder', 'title')


# --------------------------------------------------------------------------- parsing

class Node:
    __slots__ = ('tag', 'attrs', 'start', 's0', 's1', 'end', 'kids', 'raw_start')

    def __init__(self, tag, attrs, start, s0):
        self.tag, self.attrs, self.start, self.s0 = tag, dict(attrs), start, s0
        self.s1 = self.end = None
        self.kids = []


class Tree(HTMLParser):
    def __init__(self, src):
        super().__init__(convert_charrefs=False)
        self.src = src
        self.lines = [0]
        for m in re.finditer('\n', src):
            self.lines.append(m.end())
        self.root = Node('#root', [], 0, 0)
        self.root.s1 = self.root.end = len(src)
        self.stack = [self.root]
        self.starts = []          # (offset, raw start tag, node) for attribute extraction
        self.feed(src)

    def off(self):
        line, col = self.getpos()
        return self.lines[line - 1] + col

    def handle_starttag(self, tag, attrs):
        start = self.off()
        raw = self.get_starttag_text()
        n = Node(tag, attrs, start, start + len(raw))
        self.stack[-1].kids.append(n)
        self.starts.append((start, raw, n))
        if tag in VOID:
            n.s1 = n.end = n.s0
        else:
            self.stack.append(n)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and self.stack[-1].tag == tag:
            n = self.stack.pop()
            n.s1 = n.end = n.s0

    def handle_endtag(self, tag):
        start = self.off()
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                n = self.stack[i]
                n.s1 = start
                n.end = start + len(f'</{tag}>')
                del self.stack[i:]
                return


def has_letters(raw):
    text = re.sub(r'<[^>]+>|&#?\w+;', '', raw)
    return re.search(r'[^\W\d_]', text) is not None


def all_inline(node):
    return all(k.tag in INLINE and all_inline(k) for k in node.kids)


def is_skippable(raw):
    t = raw.strip()
    return (not t) or t == 'Myers' or re.fullmatch(r'[\w.+-]+@[\w.-]+', t) or re.fullmatch(r'https?://\S+', t)


def spans(src):
    """All translatable spans: (start, end, key) in document order."""
    tree = Tree(src)
    out = []

    def gaps(node):
        pos = node.s0
        for k in node.kids:
            yield pos, k.start
            pos = k.end
        yield pos, node.s1

    def visit(node):
        if node.tag in SKIP:
            return
        direct = [(a, b) for a, b in gaps(node) if has_letters(src[a:b])]
        if node.tag != '#root' and direct and all_inline(node):
            a, b = node.s0, node.s1
            raw = src[a:b]
            lead = len(raw) - len(raw.lstrip())
            raw_s = raw.strip()
            if not is_skippable(raw_s):
                out.append((a + lead, a + lead + len(raw_s), raw_s))
            return
        for a, b in direct:
            raw = src[a:b]
            lead = len(raw) - len(raw.lstrip())
            raw_s = raw.strip()
            if not is_skippable(raw_s):
                out.append((a + lead, a + lead + len(raw_s), raw_s))
        for k in node.kids:
            visit(k)

    visit(tree.root)

    for start, raw, node in tree.starts:
        names = list(ATTRS) + [a for a in node.attrs if a.startswith('data-msg-')]
        for name in names:
            m = re.search(r'\s%s="([^"]*)"' % re.escape(name), raw)
            if m and has_letters(m.group(1)):
                out.append((start + m.start(1), start + m.end(1), m.group(1)))
        if node.tag == 'meta':
            key = node.attrs.get('name') or node.attrs.get('property')
            if key in ('description', 'og:title', 'og:description'):
                m = re.search(r'\scontent="([^"]*)"', raw)
                if m:
                    out.append((start + m.start(1), start + m.end(1), m.group(1)))
    out.sort()
    return out


# --------------------------------------------------------------------------- translating

def tags_of(s):
    return re.findall(r'<[^>]+>', s)


def apply(src, table, report=None, page=''):
    """Replace every span with its translation (English stays when missing)."""
    res = []
    last = 0
    for a, b, key in spans(src):
        tr = table.get(key)
        if tr is None or not tr.strip():
            if report is not None:
                report['missing'].setdefault(key, []).append(page)
            tr = key
        elif tags_of(tr) != tags_of(key):
            if report is not None:
                report['broken'].append((key, tr))
            tr = key
        res.append(src[last:a])
        res.append(tr)
        last = b
    res.append(src[last:])
    return ''.join(res)


# --------------------------------------------------------------------------- finishing touches

def prefix_paths(html):
    """Pages in cs/ and de/ sit one level down: point shared assets at ../"""
    def fix(m):
        attr, val = m.group(1), m.group(2)
        if re.match(r'(https?:|#|mailto:|tel:|data:|\.\./|javascript:|FORM_ENDPOINT)', val):
            return m.group(0)
        if re.match(r'(index|privacy|terms)\.html(#.*)?$', val):
            return m.group(0)
        return f'{attr}="../{val}"'
    return re.sub(r'\b(href|src|srcset|data-src|data-src-m|poster)="([^"]*)"', fix, html)


def rel(frm, to, page):
    """Relative link from a page in language `frm` to the same page in language `to`."""
    name = '' if page == 'index.html' else page
    if frm == 'en':
        return name or './' if to == 'en' else f'{to}/{name}'
    if to == frm:
        return name or 'index.html'
    if to == 'en':
        return f'../{name}' if name else '../'
    return f'../{to}/{name}'


def switcher(lang, page, mobile=False):
    items = []
    for code, (label, name, _, _) in LANGS.items():
        cur = ' aria-current="true"' if code == lang else ''
        items.append(f'<a href="{rel(lang, code, page)}" hreflang="{code}" lang="{code}" title="{name}"{cur}>{label}</a>')
    cls = 'lang lang--menu' if mobile else 'lang'
    return f'<div class="{cls}" role="group" aria-label="{LANGS[lang][3]}">{"".join(items)}</div>'


def seo(lang, page):
    path = '' if page == 'index.html' else page
    url = lambda c: SITE + ('' if c == 'en' else f'{c}/') + path
    lines = [f'<link rel="canonical" href="{url(lang)}">']
    for c in LANGS:
        lines.append(f'<link rel="alternate" hreflang="{c}" href="{url(c)}">')
    lines.append(f'<link rel="alternate" hreflang="x-default" href="{url("en")}">')
    lines.append(f'<meta property="og:locale" content="{LANGS[lang][2]}">')
    lines.append(f'<meta property="og:url" content="{url(lang)}">')
    return '\n  '.join(lines)


AUTO = ('<script>(function(){try{var l=localStorage.getItem("myers-lang")||'
        '((navigator.languages&&navigator.languages[0])||navigator.language||"").slice(0,2).toLowerCase();'
        'if(l==="cs"||l==="de")location.replace(l+"/"+location.hash)}catch(e){}})()</script>')


def finish(html, lang, page):
    html = re.sub(r'<!--LANG-->.*?<!--/LANG-->|<!--LANG-->', f'<!--LANG-->{switcher(lang, page)}<!--/LANG-->', html, flags=re.S)
    html = re.sub(r'<!--LANG-M-->.*?<!--/LANG-M-->|<!--LANG-M-->', f'<!--LANG-M-->{switcher(lang, page, True)}<!--/LANG-M-->', html, flags=re.S)
    block = seo(lang, page)
    if lang == 'en' and page == 'index.html':
        block += '\n  ' + AUTO
    html = re.sub(r'<!--SEO-->.*?<!--/SEO-->|<!--SEO-->', f'<!--SEO-->\n  {block}\n  <!--/SEO-->', html, flags=re.S)
    html = re.sub(r'<html lang="[^"]*"', f'<html lang="{lang}"', html, count=1)
    html = re.sub(r'(<input type="hidden" name="language" value=")[^"]*"', rf'\g<1>{lang}"', html)
    if lang != 'en':
        html = prefix_paths(html)
    return html


def strip_finished(html):
    html = re.sub(r'<!--LANG-->.*?<!--/LANG-->', '<!--LANG-->', html, flags=re.S)
    html = re.sub(r'<!--LANG-M-->.*?<!--/LANG-M-->', '<!--LANG-M-->', html, flags=re.S)
    return re.sub(r'<!--SEO-->.*?<!--/SEO-->', '<!--SEO-->', html, flags=re.S)


# --------------------------------------------------------------------------- main

def load(lang):
    f = I18N / f'{lang}.json'
    return json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}


def main():
    raw = {p: strip_finished((ROOT / p).read_text(encoding='utf-8')) for p in PAGES}
    keys = []
    for p in PAGES:
        for _, _, k in spans(raw[p]):
            if k not in keys:
                keys.append(k)

    if '--keys' in sys.argv:
        I18N.mkdir(exist_ok=True)
        (I18N / '_keys.json').write_text(json.dumps(keys, ensure_ascii=False, indent=1), encoding='utf-8')
        print(f'{len(keys)} strings -> tools/i18n/_keys.json')
        return

    problems = 0
    for lang in LANGS:
        table = load(lang) if lang != 'en' else {}
        report = {'missing': {}, 'broken': []}
        for p in PAGES:
            html = apply(raw[p], table, report, p) if lang != 'en' else raw[p]
            html = finish(html, lang, p)
            out = ROOT / p if lang == 'en' else ROOT / lang / p
            out.parent.mkdir(exist_ok=True)
            out.write_text(html, encoding='utf-8')
        if lang != 'en':
            extra = [k for k in table if k not in keys]
            print(f'{lang}: {len(keys) - len(report["missing"])}/{len(keys)} translated'
                  f', {len(report["missing"])} missing, {len(report["broken"])} with changed markup, {len(extra)} unused')
            problems += len(report['missing']) + len(report['broken'])
            if '--check' in sys.argv:
                for k in report['missing']:
                    print('  MISSING:', k[:90])
                for k, t in report['broken']:
                    print('  MARKUP :', k[:60], '=>', t[:60])
                for k in extra[:20]:
                    print('  UNUSED :', k[:90])
    return problems


if __name__ == '__main__':
    main()
