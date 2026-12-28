#!/usr/bin/env python3
"""Finalize canonical, Open Graph/Twitter, JSON-LD URLs, sitemap, robots and 404 before GitHub Pages deployment.
Use source templates with relative links and a fresh output directory (default _site).
Only the public website is copied; SEO research and tools are excluded.
"""
import argparse
import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import urljoin, urlparse
from xml.etree.ElementTree import Element, SubElement, register_namespace, tostring

ROOT = Path(__file__).resolve().parent.parent
CONTENT_UPDATED = '2026-12-28'  # samakan dengan UPDATED_ISO di tools/source/build.py
URL_KEYS = {'@id', 'url', 'image', 'item', 'logo', 'contentUrl'}
PUBLIC_FILES = (
    'index.html',
    '404.html',
    '.nojekyll',
    'llms.txt',
    'assets',
    'wilayah',
    'motor-honda',
    'pembelian-cash',
    'kredit-motor-honda',
    'lokasi-dealer',
)
SOCIAL_TAGS = (
    'og:image',
    'og:image:type',
    'og:image:width',
    'og:image:height',
    'og:image:alt',
    'twitter:card',
    'twitter:title',
    'twitter:description',
    'twitter:image',
    'twitter:image:alt',
)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('base_url', help='https://username.github.io/repository/ or custom domain')
    p.add_argument('--output', default='_site')
    p.add_argument('--in-place', action='store_true', help='Finalize HTML in a clean source copy for branch deployment')
    args = p.parse_args()
    base = args.base_url.rstrip('/') + '/'
    parsed = urlparse(base)
    if parsed.scheme not in ('https', 'http') or not parsed.netloc or parsed.query or parsed.fragment or parsed.username:
        raise SystemExit('Use a valid full deployment URL.')
    output = ROOT if args.in_place else (ROOT / args.output).resolve()
    if not args.in_place:
        if output == ROOT or output in ROOT.parents:
            raise SystemExit('Unsafe output directory.')
        if output.exists():
            raise SystemExit(f'Output already exists: {output}. Remove it manually or use another folder.')
        output.mkdir(parents=True)
        for name in PUBLIC_FILES:
            source = ROOT / name
            if source.is_dir():
                shutil.copytree(source, output / name)
            elif source.exists():
                shutil.copy2(source, output / name)
            elif name != 'llms.txt':  # llms.txt is optional for older source copies
                raise FileNotFoundError(source)

    def absolute(v, page_url, key=None):
        if isinstance(v, dict):
            return {k: absolute(item, page_url, k) for k, item in v.items()}
        if isinstance(v, list):
            return [absolute(x, page_url, key) for x in v]
        if isinstance(v, str) and key in URL_KEYS and not v.startswith(('https://', 'http://', '#', 'mailto:', 'tel:')):
            return urljoin(page_url, v)
        return v

    def unresolved(v, key=None):
        if isinstance(v, dict):
            return any(unresolved(item, k) for k, item in v.items())
        if isinstance(v, list):
            return any(unresolved(x, key) for x in v)
        return isinstance(v, str) and key in URL_KEYS and not v.startswith(('https://', 'http://'))

    ns = 'http://www.sitemaps.org/schemas/sitemap/0.9'
    register_namespace('', ns)
    sitemap = Element('{' + ns + '}urlset')
    count = 0
    for path in sorted(output.rglob('index.html')):
        parts = path.relative_to(output).parts
        if any(x.startswith('.') or x == '_site' for x in parts):
            continue
        rel_dir = path.parent.relative_to(output).as_posix()
        loc = urljoin(base, '' if rel_dir == '.' else rel_dir + '/')
        s = path.read_text(encoding='utf-8')
        new = (
            '<!-- SEO:PRODUCTION:START -->'
            f'<link rel="canonical" href="{html.escape(loc, quote=True)}">'
            f'<meta property="og:url" content="{html.escape(loc, quote=True)}">'
            '<!-- SEO:PRODUCTION:END -->'
        )
        s, n = re.subn(r'<!-- SEO:PRODUCTION:START -->.*?<!-- SEO:PRODUCTION:END -->', lambda _: new, s, flags=re.S)
        if n != 1:
            raise RuntimeError(f'Unexpected template markers: {path}')

        # Convert og:image and twitter:image to absolute URLs and verify the files exist in the output.
        for tag in ('og:image', 'twitter:image'):
            pattern = r'(<meta (?:property|name)="' + re.escape(tag) + r'" content=")([^"]+)(">)'

            def abs_image(m):
                abs_url = urljoin(loc, html.unescape(m.group(2)))
                if not abs_url.startswith(base):
                    raise RuntimeError(f'Image outside deployment base: {abs_url}')
                local = output / abs_url[len(base):]
                if not local.exists():
                    raise RuntimeError(f'Missing social image: {local}')
                return m.group(1) + html.escape(abs_url, quote=True) + m.group(3)

            s, n = re.subn(pattern, abs_image, s)
            if n != 1:
                raise RuntimeError(f'Expected exactly one {tag} in {path}, found {n}')
        for tag in SOCIAL_TAGS:
            pattern = r'<(?:meta|link) (?:property|name)="' + re.escape(tag) + r'"'
            if len(re.findall(pattern, s)) != 1:
                raise RuntimeError(f'Expected exactly one {tag} in {path}')

        def abs_jsonld(m):
            data = absolute(json.loads(m.group(2)), loc)
            if unresolved(data):
                raise RuntimeError(f'Unresolved relative URL in JSON-LD: {path}')
            payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
            return m.group(1) + payload + m.group(3)

        s, n = re.subn(r'(<script type="application/ld\+json">)(.*?)(</script>)', abs_jsonld, s, flags=re.S)
        if n != 1:
            raise RuntimeError(f'Expected one JSON-LD block in {path}, found {n}')
        path.write_text(s, encoding='utf-8')
        node = SubElement(sitemap, '{' + ns + '}url')
        SubElement(node, '{' + ns + '}loc').text = loc
        SubElement(node, '{' + ns + '}lastmod').text = CONTENT_UPDATED
        count += 1
    (output / 'sitemap.xml').write_bytes(tostring(sitemap, encoding='utf-8', xml_declaration=True))
    (output / 'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: ' + urljoin(base, 'sitemap.xml') + '\n', encoding='utf-8')
    f = output / '404.html'
    s = f.read_text(encoding='utf-8')
    s = re.sub(r'(<a id="home" href=")[^"]+(">)', lambda m: m.group(1) + html.escape(base, quote=True) + m.group(2), s)
    f.write_text(s, encoding='utf-8')
    # Redirect URL lama v1 (/motor-honda/vario/) ke katalog v2; meta refresh 0 detik + link fallback.
    legacy = output / 'motor-honda' / 'vario' / 'index.html'
    legacy.parent.mkdir(parents=True, exist_ok=True)
    target = urljoin(base, 'motor-honda/')
    esc = html.escape(target, quote=True)
    legacy.write_text(
        '<!doctype html><html lang="id"><head><meta charset="utf-8">'
        '<title>Motor Honda Vario — pindah ke katalog | Mas Yusuf</title>'
        f'<link rel="canonical" href="{esc}"><meta name="robots" content="noindex,follow">'
        f'<meta http-equiv="refresh" content="0; url={esc}">'
        f'<script>location.replace({json.dumps(target)});</script></head>'
        f'<body><p>Halaman Vario telah dipindahkan ke <a href="{esc}">katalog motor Honda Soloraya</a>.</p></body></html>',
        encoding='utf-8',
    )
    print(f'Configured {count} index pages at {base} -> {output} (+ legacy vario redirect)')


if __name__ == '__main__':
    main()
