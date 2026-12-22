import os, json, urllib.request, datetime as dt, collections, html, math
user='NEXxUS-07'
def get(path):
    headers={'User-Agent':'Kaushik-Profile-Monitor'}
    if os.getenv('GH_TOKEN'):headers['Authorization']='Bearer '+os.environ['GH_TOKEN']
    with urllib.request.urlopen(urllib.request.Request('https://api.github.com/'+path,headers=headers),timeout=20) as f:return json.load(f)
repos=[r for r in get('users/'+user+'/repos?per_page=100') if not r['private'] and not r['fork'] and r['name'].lower()!=user.lower()]
events=[e for e in get('users/'+user+'/events/public') if e['repo']['name'].split('/')[-1].lower()!=user.lower()]
languages=collections.Counter()
stack={}
for r in repos:
    data=get('repos/'+r['full_name']+'/languages')
    languages.update(data)
    stack[r['name']]=next(iter(data),'—')
today=dt.datetime.now(dt.timezone.utc).date()
days=[str(today-dt.timedelta(days=i)) for i in reversed(range(14))]
events=[e for e in events if e['created_at'][:10] in days]
colors=['#ffd087','#ff6748','#ff9c60','#ffeaaf','#e6486c']
green,cyan,purple,gold,pink=colors
white='#fff0d7'; gray='#d0aea2';grid='#41212a'
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="670" viewBox="0 0 1080 670"><rect width="1080" height="670" rx="16" fill="#100710"/>']
add=svg.append
add('<defs><radialGradient id="flare"><stop stop-color="#f02f12"/><stop offset=".4" stop-color="#9c0b14"/><stop offset="1" stop-color="#270312" stop-opacity="0"/></radialGradient><linearGradient id="night" x2="1" y2="1"><stop stop-color="#230910"/><stop offset=".65" stop-color="#0b060f"/></linearGradient></defs>')
add('<ellipse cx="540" cy="55" rx="275" ry="115" fill="url(#flare)"/><ellipse cx="540" cy="51" rx="107" ry="10" transform="rotate(-16 540 51)" stroke="#ff9654" fill="none"/><circle cx="540" cy="51" r="31" fill="#100107" stroke="#ff561f" stroke-width="9"/><circle cx="540" cy="51" r="31" fill="#100107" stroke="#fff1b9" stroke-width="3"/>')
def text(x,y,s,z=18,c=white,anchor='start',bold=400):
    add(f'<text x="{x}" y="{y}" fill="{c}" font-size="{z}" font-weight="{bold}" text-anchor="{anchor}" font-family="DejaVu Sans,Arial,sans-serif">{html.escape(str(s))}</text>')
def rect(x,y,w,h,c,r=3):add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')
def panel(x,y,w,h,title,c):
    rect(x,y,w,h,'url(#night)',10);text(x+18,y+37,'✦',19,c)
    text(x+45,y+37,title,20,white,'start',700)
    rect(x+20,y+55,w-40,1,grid)
text(24,46,'Activity Monitor',32,green,'start',700)
text(26,76,'NEXxUS-07    /    Public GitHub activity',18,gray)
text(1052,44,'●   SNAPSHOT     '+str(today)+' UTC',16,green,'end')
text(1052,76,f'{len(repos)} original repositories  ·  {len(languages)} languages',18,white,'end')
panel(20,100,320,550,'Code by language',green)
panel(354,100,706,270,'Activity history',cyan)
panel(354,384,370,266,'Featured repositories',purple)
panel(738,384,322,266,'Event breakdown',gold)
total=sum(languages.values()) or 1
top=languages.most_common(4)
top.append(('Other',total-sum(n for _,n in top)))
def arc(start,end,color):
    def point(p):return f'{180-111*math.cos(p*math.pi):.2f} {302-111*math.sin(p*math.pi):.2f}'
    add(f'<path d="M{point(start)} A111 111 0 0 1 {point(end)}" fill="none" stroke="{color}" stroke-width="22"/>')
pos=0
for i,(name,n) in enumerate(top):
    f=n/total
    if f>.004:arc(pos,pos+f-.004,colors[i])
    pos+=f
    y=364+i*51
    text(42,y,name,17);text(316,y,f'{100*f:.1f}%',17,colors[i],'end')
    rect(42,y+10,274,7,grid);rect(42,y+10,274*f,7,colors[i])
text(180,280,f'{total/1e6:.1f} MB',30,white,'middle',700)
text(180,308,'source code',16,gray,'middle')
text(42,632,'GitHub language bytes',15,gray)
text(1038,137,'14 days  /  UTC',16,gray,'end')
series=[]
for typ in ['PushEvent','PullRequestEvent']:
    series.append([sum(e['type']==typ and e['created_at'][:10]==d for e in events) for d in days])
scale=max(4,math.ceil(max(map(max,series))/4)*4)
for j in range(5):
    y=292-28*j;rect(404,y,625,1,grid);text(393,y+5,j*scale//4,14,gray,'end')
for i in [0,3,6,9,13]:text(405+48*i,315,days[i][5:],14,gray,'middle')
for arr,c,x,name in zip(series,[green,cyan],[383,563],['Pushes','PR events']):
    pts=' '.join(f'{405+48*i},{292-112*n/scale}' for i,n in enumerate(arr))
    add(f'<polygon points="405,292 {pts} 1029,292" fill="{c}" opacity=".09"/><polyline points="{pts}" stroke="{c}" stroke-width="3" stroke-linejoin="round" fill="none"/>')
    for i,n in enumerate(arr):
        if n:add(f'<circle cx="{405+48*i}" cy="{292-112*n/scale}" r="4" fill="{c}"/>')
    rect(x,340,21,4,c);text(x+30,347,name+'  '+str(sum(arr)),16,c)
for i,(repo,label) in enumerate([('SkinFair','SkinFair'),('NEXXSNAP','NEXXSNAP'),('NEXXUS-WIFI-TOOLS','WiFi tools'),('Portfolio','Portfolio')]):
    y=480+46*i;text(376,y,label,18);text(702,y,stack.get(repo,'—'),17,cyan,'end')
    if i<3:rect(376,y+15,326,1,grid)
types=collections.Counter(e['type'] for e in events)
for i,(name,n) in enumerate([('Pull requests',types['PullRequestEvent']),('Pushes',types['PushEvent']),('Creates',types['CreateEvent']),('Other',sum(v for k,v in types.items() if k not in ('PullRequestEvent','PushEvent','CreateEvent')))]):
    y=471+i*43;text(758,y,name,16);text(1038,y,n,16,colors[[1,0,2,3][i]],'end')
    rect(758,y+9,280,6,grid);rect(758,y+9,280*n/max(1,len(events)),6,colors[[1,0,2,3][i]])
text(758,640,'Public events · 14 days',15,gray)
# Public contribution calendar. Use the same data for streaks and weekly totals.
import subprocess
query='{user(login:"NEXxUS-07"){contributionsCollection{totalPullRequestContributions contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
collection=json.loads(subprocess.check_output(['gh','api','graphql','-f','query='+query]))['data']['user']['contributionsCollection']
weeks=[w['contributionDays'] for w in collection['contributionCalendar']['weeks']]
counts=[d['contributionCount'] for w in weeks for d in w]
current=best=0
for n in (counts if counts[-1] else counts[:-1]):
    current=current+1 if n else 0
    best=max(best,current)
svg[0]=svg[0].replace('670','1220')
panel(20,666,1040,340,'Contributions',green)
text(1036,704,'Rolling year · GitHub calendar',17,gray,'end')
for i,(name,v) in enumerate([('Contributions',sum(counts)),('Current streak',str(current)+' d'),('Best streak',str(best)+' d'),('PRs opened',collection['totalPullRequestContributions']),('Stars',sum(r['stargazers_count'] for r in repos)),('Forks',sum(r['forks_count'] for r in repos))]):
    text(46+i*169,765,v,29,white,'start',700)
    text(46+i*169,793,name,17,gray)
path=[]
for i,w in enumerate(weeks):
    for j,d in enumerate(w):
        x=46+i*18.6;y=814+j*19
        n=d['contributionCount']
        rect(x,y,15,15,['#261821','#773122','#c8451d','#ff773d','#ffd289'][min(4,n)])
    path.extend((46+i*18.6+7.5,821.5+j*19) for j in (range(len(w)) if i%2==0 else reversed(range(len(w)))))
points=' '.join(f'{x:.1f},{y}' for x,y in path)
add(f'<path class="snake" d="M{points}" pathLength="1000" stroke="#ffbc70" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="14 986"/>')
add('<style>@keyframes crawl{to{stroke-dashoffset:-1000}}@media(prefers-reduced-motion:no-preference){.snake{animation:crawl 46s linear infinite}}</style>')
text(46,979,weeks[0][0]['date'],16,gray)
text(1030,979,weeks[-1][-1]['date'],16,gray,'end')
text(540,979,f'{sum(n>0 for n in counts)} active days · Most code by bytes in {top[0][0]}',17,white,'middle')
panel(20,1022,504,178,'Weekly contributions',cyan)
totals=[sum(d['contributionCount'] for d in w) for w in weeks[-12:]]
for i,v in enumerate(totals):
    h=55*v/max(1,max(totals))
    rect(45+i*39,1180-h,25,max(2,h),green if v else grid)
    text(58+i*39,1171-h,v,14,gray,'middle')
panel(538,1022,522,178,'Latest pushes',gold)
for i,r in enumerate(sorted(repos,key=lambda r:r['pushed_at'],reverse=True)[:3]):
    text(562,1110+i*33,r['name'][:26],18,white)
    text(1034,1110+i*33,r['pushed_at'][:10],16,gray,'end')
add("""<style>
@keyframes trace{from{stroke-dashoffset:1400}to{stroke-dashoffset:0}}
polyline{stroke-dasharray:1400;animation:trace 2.4s ease-out}
@keyframes expand{from{transform:scaleX(0)}}
rect[height="7"],rect[height="6"]{transform-box:fill-box;transform-origin:left;animation:expand 1.2s ease-out}
@keyframes blink{to{opacity:.5}}circle[r="4"]{animation:blink 2s ease-in-out infinite alternate}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
</style></svg>""")

# A content-specific URL keeps the GitHub image cache in sync with the README.
from pathlib import Path
import hashlib,re
data='\n'.join(svg)
output=Path('activity')/('eclipse-'+hashlib.sha256(data.encode()).hexdigest()[:14]+'.svg')
readme=Path('README.md')
updated,n=re.subn(r'\./activity/eclipse-[a-f0-9]+\.svg','./'+str(output),readme.read_text())
assert n==1
# Compact, themed GitHub summary for the top-level README.
mini=['<svg xmlns="http://www.w3.org/2000/svg" width="1122" height="248" viewBox="0 0 1122 248"><rect width="1122" height="248" fill="#090808"/><path d="M14 52H1108M14 245H1108M531 68V223" stroke="#aa683a"/><text x="31" y="37" font-family="Georgia,serif" font-weight="bold" font-size="35" fill="#fff2d4">GitHub activity</text>']
def label(x,y,s,size=16,color='#eeddbd',align='start'):
    mini.append(f'<text x="{x}" y="{y}" font-family="monospace" text-anchor="{align}" font-size="{size}" fill="{color}">{s}</text>')
label(1088,35,'PUBLIC EVENTS  /  14 DAYS     +     CONTRIBUTIONS  /  30 WEEKS',14,'#ffc175','end')
for j in range(5):
    y=184-26*j
    mini.append(f'<path d="M56 {y}H491" stroke="#352721"/>')
    label(44,y+5,j*scale//4,14,align='end')
for i in (0,4,9,13):label(58+i*33,204,days[i][5:],14,align='middle')
for arr,color,x,key in zip(series,['#ffcf74','#f06830'],[60,234],['Pushes','PR events']):
    pts=' '.join(f'{58+i*33},{184-104*n/scale}' for i,n in enumerate(arr))
    mini.append(f'<polygon points="58,184 {pts} 487,184" fill="{color}" opacity=".08"/><polyline points="{pts}" stroke="{color}" fill="none" stroke-width="3"/><path d="M{x} 226h36" stroke="{color}" stroke-width="4"/>')
    label(x+48,231,key)
trail=[]
for i,week in enumerate(weeks[-30:]):
    for j,d in enumerate(week):
        x=559+18*i;y=77+18*j
        c=['#372116','#85442a','#c66a36','#f19841','#ffdb7e'][min(4,d['contributionCount'])]
        mini.append(f'<rect x="{x}" y="{y}" width="14" height="14" rx="2" fill="{c}"/>')
    trail.extend(f'{566+18*i},{84+18*j}' for j in (range(len(week)) if i%2==0 else reversed(range(len(week)))))
mini.append('<path d="M'+' '.join(trail)+'" stroke="#ffdc84" stroke-width="6" stroke-linejoin="round" fill="none" pathLength="1000" stroke-dasharray="24 976" stroke-linecap="round"/><style>@media(prefers-reduced-motion:no-preference){path[pathLength]{animation:run 35s linear infinite}polyline{stroke-dasharray:1400;animation:trace 2s ease-out}}@keyframes run{to{stroke-dashoffset:-1000}}@keyframes trace{from{stroke-dashoffset:1400}}</style>')
label(559,229,str(sum(d['contributionCount'] for w in weeks[-30:] for d in w))+' contributions')
label(1090,229,str(today)+' UTC',15,'#d8ae79','end')
mini.append('</svg>')
brief=''.join(mini)
short=Path('activity')/('summary-'+hashlib.sha256(brief.encode()).hexdigest()[:14]+'.svg')
updated,n=re.subn(r'\./activity/summary-[a-f0-9]+\.svg','./'+str(short),updated)
assert n==1
short.write_text(brief)
for old in short.parent.glob('summary-*.svg'):
    if old!=short:old.unlink()

output.write_text(data)
readme.write_text(updated)
for old in output.parent.glob('eclipse-*.svg'):
    if old!=output:old.unlink()
Path('monitor.svg').write_text(data)
