"""Render aggregate public repository data. Uses the built-in workflow token for GitHub API rate limits."""
from collections import Counter
from datetime import date
from urllib.request import Request, urlopen
from pathlib import Path
import json, subprocess, tempfile

user = 'egemenulutas123-wq'
def get(url):
    with urlopen(Request(url, headers={'User-Agent':'public-profile'}),timeout=25) as r:
        return r.read()

repos = json.loads(subprocess.check_output(['gh','api',f'users/{user}/repos?type=owner&per_page=100']))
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

# Use only the public contribution grid. No private repository names or tokens.
query='query {user(login:"egemenulutas123-wq"){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionLevel}}}}}}'
weeks=json.loads(subprocess.check_output(['gh','api','graphql','-f','query='+query]))['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
levels=['NONE','FIRST_QUARTILE','SECOND_QUARTILE','THIRD_QUARTILE','FOURTH_QUARTILE']
days={day['date']:levels.index(day['contributionLevel']) for week in weeks for day in week['contributionDays']}
if len(days)>=350:
    dates=sorted(days)[-365:]
    offset=(date.fromisoformat(dates[0]).weekday()+1)%7
    grid=['<svg xmlns="http://www.w3.org/2000/svg" width="1076" height="156" viewBox="0 0 1076 156"><rect width="1076" height="156" rx="14" fill="#0c1828"/>']
    for i,day in enumerate(dates,offset):
        color=['#213049','#27546b','#287f89','#37bfae','#64f4cc'][days[day]]
        grid.append(f'<rect x="{10+i//7*20}" y="{10+i%7*20}" width="16" height="16" rx="4" fill="{color}"/>')
    path='M18 18 '+ ' '.join(('H1058' if row%2==0 else 'H18')+(' v20' if row<6 else '') for row in range(7))
    grid.append(f'<style>@media(prefers-reduced-motion:no-preference){{path{{animation:scan 52s linear infinite}}@keyframes scan{{to{{stroke-dashoffset:-8000}}}}}}</style><path d="{path}" fill="none" stroke="#bb9aff" stroke-width="9" stroke-linecap="round" stroke-dasharray="72 7928"/></svg>')
    Path('images/calendar.svg').write_text(''.join(grid))
else:
    raise ValueError('Public contribution grid unavailable')
