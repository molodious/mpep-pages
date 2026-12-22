#!/usr/bin/env python3
"""
MPEP Pages — CI Deploy Script
Runs in GitHub Actions. Detects which HTML files changed in the last commit
and deploys only those to WordPress.
"""

import json, os, re, subprocess, sys, base64
import requests
from requests.auth import HTTPBasicAuth

# ── Config ────────────────────────────────────────────────────────────────────
WP_BASE   = 'https://mechanicalpeexamprep.com/wp-json/wp/v2'
WP_USER   = 'dan'
WP_PASS   = os.environ['WP_PASSWORD']   # set as GitHub Secret
CACHE_URL = 'https://mechanicalpeexamprep.com/wp-json/elementor/v1/cache'
CF_TOKEN  = os.environ.get('CLOUDFLARE_API_TOKEN')
CF_ZONE   = os.environ.get('CLOUDFLARE_ZONE_ID')
HEADERS   = {
    # Cloudflare/ModSecurity returns 406 to python-requests' default UA.
    'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                   'AppleWebKit/537.36 (KHTML, like Gecko) '
                   'Chrome/120.0.0.0 Safari/537.36'),
    'Accept': 'application/json',
}

with open('pages.json') as f:
    PAGES = json.load(f)

# ── Helpers ───────────────────────────────────────────────────────────────────
# Types that must stay as inline text — base64-ing them would destroy the payload.
NON_JS_TYPES = {
    'application/ld+json', 'application/json', 'text/template', 'text/x-template',
    'text/html', 'text/plain',
}


def protect_inline_scripts(html: str) -> str:
    """Base64 inline scripts so WordPress convert_chars cannot rewrite && to &#038;.

    Only applies to executable script blocks: anything with an explicit non-JS
    type (JSON-LD, templates) is left alone, and empty blocks are skipped.
    """
    pattern = re.compile(
        r'<script(?![^>]*\bsrc=)([^>]*)>(.*?)</script>',
        re.DOTALL | re.IGNORECASE,
    )

    def repl(m):
        attrs, js = m.group(1), m.group(2)
        t = re.search(r'\btype\s*=\s*["\']([^"\']+)', attrs, re.IGNORECASE)
        if t and t.group(1).strip().lower() in NON_JS_TYPES:
            return m.group(0)
        if not js.strip():
            return m.group(0)
        b64 = base64.b64encode(js.encode('utf-8')).decode('ascii')
        return f'<script{attrs} src="data:text/javascript;charset=utf-8;base64,{b64}"></script>'

    return pattern.sub(repl, html)


def is_app_page(html: str) -> bool:
    """A self-contained tool: inline scripts, no external <script src>.

    The marketing pages all pull in an external script, so they are untouched.
    Any new tool under tools/ matches automatically — no flag to forget.
    """
    has_external = re.search(r'<script[^>]*\bsrc=', html, re.IGNORECASE) is not None
    has_inline = re.search(
        r'<script(?![^>]*\bsrc=)[^>]*>\s*\S', html, re.IGNORECASE) is not None
    return has_inline and not has_external


def build_wp_content(html: str, filename: str) -> str:
    """Convert standalone HTML file to WordPress wp:html block content."""
    head_m = re.search(r'<head>(.*?)</head>', html, re.DOTALL)
    body_m = re.search(r'<body>(.*?)</body>', html, re.DOTALL)
    head   = head_m.group(1) if head_m else ''
    body   = body_m.group(1) if body_m else html
    head_tags = '\n'.join(re.findall(r'<(?:link|style)[^>]*>(?:.*?</style>)?', head, re.DOTALL))
    if is_app_page(html):
        body = protect_inline_scripts(body)
    return f'<!-- wp:html -->\n{head_tags}\n{body}\n<!-- /wp:html -->'

def deploy_page(filename: str) -> bool:
    info   = PAGES[filename]
    wp_id  = info['wp_id']
    title  = info['title']
    auth   = HTTPBasicAuth(WP_USER, WP_PASS)

    with open(filename, encoding='utf-8') as f:
        html = f.read()

    content = build_wp_content(html, filename)
    r = requests.post(
        f'{WP_BASE}/pages/{wp_id}',
        json={
            'content': content,
            'meta': {
                '_elementor_edit_mode': '',
                '_elementor_data': '[]',
                'template': 'elementor_canvas',
            }
        },
        auth=auth,
        headers=HEADERS,
    )
    ok = r.status_code == 200
    status = '✅' if ok else f'❌ (HTTP {r.status_code})'
    print(f'  {status} {title} → mechanicalpeexamprep.com{info["url"]}')
    if not ok:
        print(f'    {r.text[:400]}')
    return ok

def clear_elementor_cache():
    auth = HTTPBasicAuth(WP_USER, WP_PASS)
    r = requests.delete(CACHE_URL, auth=auth, headers=HEADERS)
    print(f'\n  Elementor cache cleared ({r.status_code})')

def purge_cloudflare(urls):
    if not (CF_TOKEN and CF_ZONE):
        print('  Cloudflare purge skipped (CLOUDFLARE_API_TOKEN / CLOUDFLARE_ZONE_ID not set)')
        return
    r = requests.post(
        f'https://api.cloudflare.com/client/v4/zones/{CF_ZONE}/purge_cache',
        headers={
            'Authorization': f'Bearer {CF_TOKEN}',
            'Content-Type': 'application/json',
        },
        json={'files': urls},
        timeout=30,
    )
    print(f'  Cloudflare purge ({r.status_code})')
    if r.status_code != 200:
        print(f'    {r.text[:400]}')

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    # Manual dispatch can force specific pages; otherwise detect changed HTML.
    forced = [p.strip() for p in os.environ.get('DEPLOY_PAGES', '').split(',') if p.strip()]
    if forced:
        missing = [p for p in forced if p not in PAGES]
        if missing:
            print(f'Unknown page(s): {", ".join(missing)}')
            sys.exit(1)
        changed = forced
    else:
        result = subprocess.run(
            ['git', 'diff', '--name-only', 'HEAD~1', 'HEAD'],
            capture_output=True, text=True
        )
        changed = [f for f in result.stdout.strip().splitlines()
                   if f.endswith('.html') and f in PAGES]

    if not changed:
        print('No HTML page files changed in this commit. Nothing to deploy.')
        sys.exit(0)

    print(f'Deploying {len(changed)} page(s)...\n')
    results = []
    for filename in changed:
        results.append(deploy_page(filename))

    clear_elementor_cache()
    purge_cloudflare([
        f'https://mechanicalpeexamprep.com{PAGES[f]["url"]}' for f in changed
    ])

    failed = results.count(False)
    if failed:
        print(f'\n{failed} deployment(s) failed.')
        sys.exit(1)
    else:
        print(f'\nAll {len(changed)} page(s) deployed successfully.')

if __name__ == '__main__':
    main()
