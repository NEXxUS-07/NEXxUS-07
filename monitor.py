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
output.write_text(data)
readme.write_text(updated)
for old in output.parent.glob('eclipse-*.svg'):
    if old!=output:old.unlink()
Path('monitor.svg').write_text(data)
