"""Sheregesh infographic. Usage: python gen.py OUT.png LIFT   (LIFT: works|stopped|unknown)"""
import sys, json, datetime as dt, urllib.request, urllib.parse
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from zoneinfo import ZoneInfo
import os; OUT=sys.argv[1]; os.makedirs(os.path.dirname(OUT) or '.',exist_ok=True); LIFT=sys.argv[2] if len(sys.argv)>2 else 'unknown'
TZ='Asia/Novokuznetsk'; H=(1270,970,669)
now=dt.datetime.now(ZoneInfo(TZ)); today=now.date()
def get(url,p):
    p=dict(p,latitude='52.95,52.95,52.95',longitude='87.97,87.97,87.97',elevation='1270,970,669')
    import time
    for i in range(3):
        try:
            with urllib.request.urlopen(url+'?'+urllib.parse.urlencode(p),timeout=30) as r: j=json.load(r)
            return {h:j[n]['hourly'] for n,h in enumerate(H)}
        except Exception as e:
            print('ERR',url,e,file=sys.stderr); time.sleep(5)
    return None
V='snowfall,snow_depth,temperature_2m,apparent_temperature'
Fall=get('https://api.open-meteo.com/v1/forecast',dict(timezone=TZ,hourly=V,start_date=today,end_date=today+dt.timedelta(5),models='best_match'))
d0=today.replace(year=today.year-1) if not(today.month==2 and today.day==29) else today.replace(year=today.year-1,day=28)
Aall=get('https://historical-forecast-api.open-meteo.com/v1/forecast',dict(timezone=TZ,hourly=V,start_date=d0,end_date=d0+dt.timedelta(5),models='best_match'))
F=Fall or {h:None for h in H}; A=Aall or {h:None for h in H}
def idx(d,hour): return (d-(today if d>=today else d0)).days*24+hour if False else None
def at(src,day_off,hour,key):
    if not src: return None
    v=src[key][day_off*24+hour]; return v
def day(src,off,key,fn):
    if not src: return None
    vals=[x for x in src[key][off*24:off*24+24] if x is not None]
    return fn(vals) if vals else None
def fmt(v,nd=1,suf=''):
    return 'н/д' if v is None else (f'{v:.{nd}f}'.replace('.',',').replace('-','−')+suf)
def fi(v): return 'н/д' if v is None else str(int(round(v))).replace('-','−')
hr=now.hour
MON=['января','февраля','марта','апреля','мая','июня','июля','августа','сентября','октября','ноября','декабря']
WD=['Пн','Вт','Ср','Чт','Пт','Сб','Вс']
BG='#0f2742'; CARD='#173a5e'; TXT='#ffffff'; MUT='#9fb8d1'
plt.rcParams['font.family']='DejaVu Sans'
fig=plt.figure(figsize=(10.8,14.0),dpi=100,facecolor=BG)
ax=fig.add_axes([0,0,1,1]);ax.set_xlim(0,1080);ax.set_ylim(1400,0);ax.axis('off')
def card(x,y,w,h,c=CARD): ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0,rounding_size=22',fc=c,ec='none'))
def t(x,y,s,sz=20,c=TXT,w='normal',ha='left',va='center'): ax.text(x,y,s,fontsize=sz,color=c,fontweight=w,ha=ha,va=va)
t(50,70,'ШЕРЕГЕШ',40,w='bold'); t(50,120,f'{today.day} {MON[today.month-1]} · {hr:02d}:00 по Шерегешу',20,MUT)
pc={'works':('#1f9d55','Гондола Е: работает'),'stopped':('#c0392b','Гондола Е: не работает')}.get(LIFT,('#6b7f94','Гондола Е: нет данных'))
ax.add_patch(FancyBboxPatch((690,45),340,56,boxstyle='round,pad=0,rounding_size=28',fc=pc[0],ec='none'))
t(860,73,pc[1],19,w='bold',ha='center')
t(50,185,'СЕЙЧАС',17,MUT,'bold')
for i,h in enumerate(H):
    x=50+i*330; card(x,210,320,230)
    a=at(F[h],0,hr,'temperature_2m'); f=at(F[h],0,hr,'apparent_temperature'); ya=at(A[h],0,hr,'temperature_2m')
    t(x+160,245,f'{h} м',20,MUT,'bold',ha='center')
    t(x+160,310,fmt(a)+'°',48,w='bold',ha='center')
    t(x+160,365,'ощущается '+fmt(f)+'°',19,'#8fd3ff',ha='center')
    dl='' if (a is None or ya is None) else '  ('+f'{a-ya:+.1f}'.replace('-','−').replace('.',',')+')'
    t(x+160,410,'год назад '+fmt(ya)+'°'+dl,16,MUT,ha='center')
card(50,460,490,120); card(560,460,470,120)
fresh=None if not F[1270] else sum(x or 0 for x in F[1270]['snowfall'][:hr+1])
fresh_a=None if not A[1270] else sum(x or 0 for x in A[1270]['snowfall'][:hr+1])
dep=at(F[1270],0,hr,'snow_depth'); dep=None if dep is None else dep*100
dep_a=at(A[1270],0,hr,'snow_depth'); dep_a=None if dep_a is None else dep_a*100
def diff(a,b): return 'н/д' if a is None or b is None else f'{a-b:+.0f}'.replace('-','−')+' см'
t(80,490,'Свежий снег с 00:00',17,MUT); t(80,535,fmt(fresh,1)+' см',36,w='bold'); t(300,525,'год назад: '+fmt(fresh_a,1)+' см',17,MUT); t(300,553,'разница: '+('н/д' if fresh is None or fresh_a is None else f'{fresh-fresh_a:+.1f}'.replace('-','−').replace('.',',')+' см'),17,MUT)
t(590,490,'Глубина покрова',17,MUT); t(590,535,fi(dep)+' см',36,w='bold'); t(790,525,'год назад: '+fi(dep_a)+' см',17,MUT); t(790,553,'разница: '+diff(dep,dep_a),17,MUT)
days=[]
for k in range(1,6):
    d=today+dt.timedelta(k); days.append(f'{WD[d.weekday()]} {d.day}')
t(50,625,'СНЕГ ПО ПРОГНОЗУ, см (1270 м)',17,MUT,'bold')
card(50,650,980,330)
fcs=[day(F[1270],k,'snowfall',sum) for k in range(1,6)]; lys=[day(A[1270],k,'snowfall',sum) for k in range(1,6)]
base=930; mx=max([v for v in fcs+lys if v is not None]+[3]); sc=230/mx
for i in range(5):
    cx=130+i*190
    for k,(v,c) in enumerate(((fcs[i],'#4fc3f7'),(lys[i],'#5d7a96'))):
        x=cx-50+k*52; hg=max((v or 0)*sc,3)
        ax.add_patch(plt.Rectangle((x,base-hg),44,hg,fc=c,ec='none')); t(x+22,base-hg-14,fmt(None if v is None else round(v,1)),15,ha='center')
    t(cx,955,days[i],17,MUT,ha='center')
ax.add_patch(plt.Rectangle((700,672),16,16,fc='#4fc3f7')); t(722,680,'прогноз',15,MUT)
ax.add_patch(plt.Rectangle((820,672),16,16,fc='#5d7a96')); t(842,680,'год назад',15,MUT)
t(50,1025,'ТЕМПЕРАТУРА МИН/МАКС, °C',17,MUT,'bold')
card(50,1050,980,300)
colr={1270:'#8fd3ff',970:'#4fc3f7',669:'#ffb74d'}
def rng(src,k):
    a=day(src,k,'temperature_2m',min); b=day(src,k,'temperature_2m',max)
    return 'н/д' if a is None else f'{fi(a)}…{fi(b)}'
for k,h in enumerate(H):
    cx=165+k*285
    t(cx+130,1078,f'{h} м',18,colr[h],'bold',ha='center')
    t(cx+62,1105,'прогноз',13,MUT,ha='center'); t(cx+200,1105,'год назад',13,MUT,ha='center')
ax.plot([70,1010],[1120,1120],color='#24507c',lw=1)
for j in range(5):
    y=1152+j*44; t(80,y,days[j],17,MUT)
    for k,h in enumerate(H):
        cx=165+k*285
        t(cx+62,y,rng(F[h],j+1),15,colr[h],'bold',ha='center'); t(cx+200,y,rng(A[h],j+1),15,'#c9d6e3',ha='center')
    if j<4: ax.plot([70,1010],[y+21,y+21],color='#24507c',lw=.6)
t(540,1385,'Данные: Open-Meteo · модель, не замеры',13,MUT,ha='center')
fig.savefig(OUT,facecolor=BG)
