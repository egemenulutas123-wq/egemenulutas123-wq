"""Render aggregate public repository data. No account credentials required."""
from collections import Counter
from datetime import date
from urllib.request import Request, urlopen
from pathlib import Path
import json, subprocess, tempfile

user = 'egemenulutas123-wq'
def get(url):
    with urlopen(Request(url, headers={'User-Agent':'public-profile'}),timeout=25) as r:
        return r.read()

repos = json.loads(get(f'https://api.github.com/users/{user}/repos?type=owner&per_page=100'))
assert repos and all(not r['private'] for r in repos)
langs = Counter(r['language'] or '—' for r in repos)
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="180" font-family="DejaVu Sans,sans-serif" viewBox="0 0 1000 180"><rect width="1000" height="180" rx="18" fill="#0c1828"/>']
svg.append(f'<text x="32" y="52" font-size="26" fill="white">{len(repos)} PUBLIC REPOS</text><text x="965" y="52" text-anchor="end" font-size="21" fill="#9eafc9">{date.today()}</text>')
entries=langs.most_common(4)
if len(langs)>4: entries=entries[:3]+[('Other',sum(n for _,n in langs.most_common()[3:]))]
x=32
from html import escape
for i,(name,n) in enumerate(entries):
    color=['#55e5ce','#a697ff','#76baff','#c4ceda'][i]
    width=936*n/len(repos)
    svg.append(f'<rect x="{x}" y="78" width="{max(1,width-3)}" height="18" fill="{color}" rx="5"/><text x="{32+i*234}" y="145" font-size="20" fill="{color}">{escape(name)} · {n}</text>')
    x+=width
Path('images/activity.svg').write_text(''.join(svg)+'</svg>')
gallery=Path('images/showcase.gif')
if not gallery.exists():
    with tempfile.TemporaryDirectory() as tmp:
        paths=[]
        for name in ['day','sunset','night','terrain']:
            p=Path(tmp)/(name+'.png')
            p.write_bytes(get(f'https://raw.githubusercontent.com/{user}/TerraForge-3D/main/docs/screenshots/{name}.png'))
            paths.append(str(p))
        subprocess.run(['convert','-limit','memory','256MiB','-delay','210',*paths,'-resize','680x','-colors','128','-loop','0',str(gallery)],check=True)
