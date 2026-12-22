from datetime import date,timedelta
from xp import points,progress
CITIES=['Savonlinna','Iași','Oviedo','Sofia','Rethymno','Karlsruhe','Pescara','Skövde','Cork','Rouen']
COLORS={'Amber':'#ffb850','Ocean':'#489de0','Rose':'#ff7498','Mint':'#59d6ac','Lilac':'#c099f6'}
SHOP={'Mint jacket':15,'Lilac hat':20,'Street lantern':30,'Firefly edition':60}

def stats(logs):
    today=date.today()
    monday=today-timedelta(days=today.weekday())
    days={}
    stamps=set()
    for x in logs:
        day=date.fromisoformat(x['date'])
        days[day]=days.get(day,0)+x['actual']
        if x.get('campus') in CITIES and x['actual']>=15:stamps.add(x['campus'])
    streak=0
    cursor=today if today in days else today-timedelta(days=1)
    while cursor in days:
        streak+=1
        cursor-=timedelta(days=1)
    xp=sum(sum(points(x).values()) for x in logs)
    level=progress(xp)[0]
    badges={'First step':bool(logs),'Three days':streak>=3,'Ten hours':sum(days.values())>=600,'Explorer':len(stamps)>=3,'Grand tour':len(stamps)==10,'Perfect recall':any(x.get('tested',0)>=5 and x['correct']==x['tested'] for x in logs)}
    return dict(stamps=stamps,streak=streak,level=level,coins=xp//10,today=days.get(today,0),week=sum(m for d,m in days.items() if monday<=d<=today),badges=badges)

def validate(d):
    pref=d.get('profile',{})
    if not isinstance(pref,dict):raise ValueError('Invalid profile')
    from daily import check
    check(pref)
    owned=pref.get('owned',[])
    if not isinstance(owned,list) or any(x not in SHOP for x in owned) or len(set(owned))!=len(owned):raise ValueError('Invalid inventory')
    if pref.get('campus',CITIES[0]) not in CITIES:raise ValueError('Invalid city')
    for key in ['hat','coat']:
        if pref.get(key,'Amber') not in COLORS:raise ValueError('Invalid colour')
    if any(x.get('campus') is not None and x['campus'] not in CITIES for x in d['logs']):raise ValueError('Invalid session city')
