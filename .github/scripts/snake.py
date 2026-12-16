"""Redraw assets/grid-light.svg and grid-dark.svg from the public contribution calendar."""
import re, urllib.request
html=urllib.request.urlopen(urllib.request.Request('https://github.com/users/mukulrai282/contributions',headers={'User-Agent':'profile-grid','X-Requested-With':'XMLHttpRequest'})).read().decode()
cells={}
for tag in re.findall(r'<td[^>]*ContributionCalendar-day[^>]*>',html):
    i=re.search(r'id="contribution-day-component-(\d+)-(\d+)"',tag); l=re.search(r'data-level="(\d)"',tag)
    if i and l: cells[(int(i[2]),int(i[1]))]=int(l[1])   # (week, weekday)
weeks=max(w for w,_ in cells)+1
print(len(cells),'days', sum(1 for v in cells.values() if v),'active')
# the snake runs down one week and up the next
path=[(w,d) for w in range(weeks) for d in (range(7) if w%2==0 else range(6,-1,-1))]
N=len(path); step=.055; T=round(N*step,2); P=16
def xy(w,d): return 2+w*P, 2+d*P
for theme,empty,levels,body in [('light','#ebedf0',['#b7e36b','#7fc93f','#4aa52c','#2b7a22'],'#1f7ae0'),('dark','#161b22',['#2f6b1f','#4a9a2a','#7fc93f','#c4ee6a'],'#45b6f0')]:
    css=[]; rects=[]
    for (w,d),lv in sorted(cells.items()):
        x,y=xy(w,d); fill=levels[lv-1] if lv else empty; a=''
        if lv:
            k=path.index((w,d)); p=k/N*100
            css.append(f'@keyframes c{k}{{0%,{p:.2f}%{{fill:{fill}}}{p+.01:.2f}%,97%{{fill:{empty}}}100%{{fill:{fill}}}}}')
            a=f' style="animation:c{k} {T}s linear infinite"'
        rects.append(f'<rect x="{x}" y="{y}" width="12" height="12" rx="3" fill="{fill}"{a}/>')
    moves=''.join(f'{i/N*100:.2f}%{{transform:translate({xy(*c)[0]}px,{xy(*c)[1]}px)}}' for i,c in enumerate(path))
    css.append(f'@keyframes m{{{moves}}}')
    for s in range(6,-1,-1):
        size=14-s; o=(12-size)/2
        rects.append(f'<g style="animation:m {T}s linear infinite;animation-delay:{-T+s*step:.3f}s"><rect x="{o}" y="{o}" width="{size}" height="{size}" rx="{size/2.6:.1f}" fill="{body}"/></g>')
    css.append('@media (prefers-reduced-motion:reduce){*{animation:none!important}}')
    open(f'assets/grid-{theme}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {weeks*P+2} {7*P+2}" width="{weeks*P+2}" height="{7*P+2}"><style>{"".join(css)}</style>{"".join(rects)}</svg>')
