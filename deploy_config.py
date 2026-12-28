#!/usr/bin/env python3
"""Finalize the static site for its public HTTPS URL.

Usage:
    python deploy_config.py https://username.github.io/repository/

The script is safe to re-run for the same URL. It:
- adds/updates canonical, Open Graph and Twitter Card tags on index pages;
- prefixes root-relative links for GitHub Project Pages (e.g. /repository/);
- writes sitemap.xml (indexable pages only) and robots.txt;
- keeps 404.html out of the sitemap (it is already marked noindex).
"""
import html
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urljoin, urlparse

if len(sys.argv) != 2:
    raise SystemExit("Usage: python deploy_config.py https://username.github.io/repository/")

base = sys.argv[1].rstrip('/') + '/'
p = urlparse(base)
if p.scheme != 'https' or not p.netloc or p.query or p.fragment:
    raise SystemExit('Provide a valid HTTPS website URL')

root = Path(__file__).resolve().parent
new_prefix = p.path.rstrip('/')
og_image = urljoin(base, 'assets/og-image.png')
og_alt = 'Dealer Motor Honda Soloraya - Cash & Kredit Mas Yusuf'
site_name = 'Sales Motor Honda Soloraya - Mas Yusuf'
today = date.today().isoformat()

# If the site was configured for another URL before, find the old base/prefix.
old_base = ''
old_prefix = ''
index_file = root / 'index.html'
if index_file.exists():
    m = re.search(r'<link rel="canonical" href="([^"]+)"', index_file.read_text(encoding='utf-8'))
    if m:
        old_base = m.group(1).rstrip('/') + '/'
        old_path = urlparse(old_base).path.rstrip('/')
        if old_path:
            old_prefix = old_path

deploy_re = re.compile(r'<!--seo:deploy-->.*?<!--/seo:deploy-->', re.S)
title_re = re.compile(r'<title>(.*?)</title>', re.S)
desc_re = re.compile(r'<meta name="description" content="([^"]*)">')


def attr(value):
    return html.escape(value, quote=True)


def build_block(loc, title, desc):
    return (
        '<!--seo:deploy-->'
        f'<link rel="canonical" href="{attr(loc)}">'
        f'<meta property="og:url" content="{attr(loc)}">'
        f'<meta property="og:image" content="{attr(og_image)}">'
        f'<meta property="og:image:width" content="1200">'
        f'<meta property="og:image:height" content="630">'
        f'<meta property="og:image:alt" content="{attr(og_alt)}">'
        f'<meta name="twitter:card" content="summary_large_image">'
        f'<meta name="twitter:title" content="{attr(title)}">'
        f'<meta name="twitter:description" content="{attr(desc)}">'
        f'<meta name="twitter:image" content="{attr(og_image)}">'
        '<!--/seo:deploy-->'
    )


def prefix_links(content):
    if not new_prefix:
        return content
    prefix = new_prefix.lstrip('/') + '/'
    pattern = r'(?<=href=")/(?!/)(?!' + re.escape(prefix) + r')'
    content = re.sub(pattern, '/' + prefix, content)
    pattern = r'(?<=src=")/(?!/)(?!' + re.escape(prefix) + r')'
    content = re.sub(pattern, '/' + prefix, content)
    return content


urls = []
for file in sorted(root.rglob('*.html')):
    is_index = file.name == 'index.html'
    content = file.read_text(encoding='utf-8')
    content = deploy_re.sub('', content)

    if old_base and old_base != base:
        content = content.replace(old_base, base)
    if old_prefix and old_prefix != new_prefix:
        content = content.replace(f'href="{old_prefix}/', 'href="/')
        content = content.replace(f'src="{old_prefix}/', 'src="/')

    content = prefix_links(content)

    loc = ''
    if is_index:
        rel_dir = file.parent.relative_to(root).as_posix()
        loc = urljoin(base, '' if rel_dir == '.' else rel_dir + '/')
        title_m = title_re.search(content)
        desc_m = desc_re.search(content)
        title = html.unescape(title_m.group(1)) if title_m else ''
        desc = html.unescape(desc_m.group(1)) if desc_m else ''
        block = build_block(loc, title, desc)
        if '<meta name="theme-color"' in content:
            content = content.replace('<meta name="theme-color"', block + '<meta name="theme-color"', 1)
        else:
            content = content.replace('</head>', block + '</head>', 1)
        urls.append(loc)

    file.write_text(content, encoding='utf-8')

sitemap = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'  <url><loc>{html.escape(u)}</loc><lastmod>{today}</lastmod></url>\n' for u in urls)
    + '</urlset>\n'
)
(root / 'sitemap.xml').write_text(sitemap, encoding='utf-8')
(root / 'robots.txt').write_text(
    f'User-agent: *\nAllow: /\n\nSitemap: {urljoin(base, "sitemap.xml")}\n', encoding='utf-8'
)
print(f'Configured {len(urls)} indexable pages for {base}')
print('Generated sitemap.xml and robots.txt (lastmod %s)' % today)
