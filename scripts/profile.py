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

repos = [r for page in json.loads(subprocess.check_output(['gh','api','--paginate','--slurp',f'users/{user}/repos?type=owner&per_page=100'])) for r in page]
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
query='query {user(login:"egemenulutas123-wq"){contributionsCollection{totalCommitContributions totalPullRequestContributions contributionCalendar{weeks{contributionDays{date contributionCount contributionLevel}}}}}}'
stats=json.loads(subprocess.check_output(['gh','api','graphql','-f','query='+query]))['data']['user']['contributionsCollection']
weeks=stats['contributionCalendar']['weeks']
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

from math import sqrt
from xml.etree import ElementTree
counts={d['date']:d['contributionCount'] for w in weeks for d in w['contributionDays']}
peak=max(1,max(counts.values()))
streak=best=0
for day in sorted(counts):
    streak=streak+1 if counts[day] else 0
    best=max(best,streak)
def label(x,y,value,size,color):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{escape(str(value))}</text>'
for theme in ('dark','light'):
    dark=theme=='dark'
    bg,ink,muted,base=('#0c1828','#edf6ff','#a5bad3','#243957') if dark else ('#edf4fa','#122841','#435b76','#cbdced')
    def start(height):
        return f'<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="{height}" viewBox="0 0 1100 {height}" font-family="DejaVu Sans,sans-serif"><rect width="1100" height="{height}" fill="{bg}" rx="22"/>'
    city=[start(372),label(36,44,'EGEMEN ULUTAŞ   /   CONTRIBUTION CITY',21,ink),label(735,44,dates[0]+'  —  '+dates[-1],20,muted)]
    for i,day in enumerate(dates,offset):
        week,row=divmod(i,7)
        x=131+week*17-row*15
        y=178+week*2+row*12
        n=counts[day]
        h=round(118*sqrt(n/peak)) if n else 0
        city.append(f'<g transform="translate({x},{y})"><title>{day} · {n}</title>')
        top=base
        if n:
            top,left,right=('#86f7df','#209a99','#146277') if n<peak*.5 else ('#d8c6ff','#9567e1','#5639a5')
            city.append(f'<path fill="{left}" d="M-13 0l13 5v-{h}l-13 -5Z"/><path fill="{right}" d="M0 5l14 -9v-{h}l-14 9Z"/>')
        city.append(f'<path fill="{top}" d="M-13 {-h}l14 -9 13 5 -14 9Z"/></g>')
    city.append('</svg>')
    Path(f'images/city-{theme}.svg').write_text(''.join(city))
    for lang in ('tr','en'):
        titles=['Açık depo','Yıldız','Commit','Pull request','En uzun seri'] if lang=='tr' else ['Public repos','Stars','Commits','Pull requests','Best streak']
        values=[len(repos),sum(r['stargazers_count'] for r in repos),stats['totalCommitContributions'],stats['totalPullRequestContributions'],str(best)+(' gün' if lang=='tr' else ' days')]
        panel=start(135)
        for i,(title,value) in enumerate(zip(titles,values)):
            panel+=label(34+i*216,50,title,21,muted)+label(34+i*216,104,value,39,ink)
        Path(f'images/stats-{lang}-{theme}.svg').write_text(panel+'</svg>')
for path in Path('images').glob('*.svg'):
    ElementTree.parse(path)
