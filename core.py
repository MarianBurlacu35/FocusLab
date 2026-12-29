from xp import results
from datetime import date,timedelta
import sqlite3,json

def connect(path):
    db=sqlite3.connect(path)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS workspace(name TEXT PRIMARY KEY, daily INTEGER, proposal TEXT, reading TEXT, rev INTEGER);
    CREATE TABLE IF NOT EXISTS task(id INTEGER PRIMARY KEY, space TEXT REFERENCES workspace(name), title TEXT, estimate INTEGER CHECK(estimate>0), due TEXT, actual INTEGER CHECK(actual>0), note TEXT, finished TEXT);
    CREATE INDEX IF NOT EXISTS task_space ON task(space,id);
    """)
    columns={x[1] for x in db.execute('pragma table_info(task)')}
    for name in ['grade REAL','correct INTEGER','tested INTEGER']:
        if name.split()[0] not in columns:db.execute('ALTER TABLE task ADD COLUMN '+name)
    if 'campus' not in columns:db.execute('ALTER TABLE task ADD COLUMN campus TEXT')
    db.execute('CREATE TABLE IF NOT EXISTS profiles(space TEXT PRIMARY KEY, prefs TEXT)')
    return db

def load(db,w):
    row=db.execute('SELECT daily,proposal,reading,rev FROM workspace WHERE name=?',(w,)).fetchone()
    d=dict(workspace=w,limit=90,proposal='',tasks=[],logs=[])
    if not row:return d,0
    pref=db.execute('SELECT prefs FROM profiles WHERE space=?',(w,)).fetchone()
    if pref:d['profile']=json.loads(pref[0])
    d.update(limit=row[0],proposal=row[1])
    if row[2]:d['read']=json.loads(row[2])
    for name,m,due,a,n,t,g,k,q,city in db.execute('SELECT title,estimate,due,actual,note,finished,grade,correct,tested,campus FROM task WHERE space=? ORDER BY id',(w,)):
        x=dict(name=name,min=m)
        if due:x['due']=due
        if a:x.update(actual=a,note=n,date=t)
        if city:x['campus']=city
        if g is not None:x['grade']=g
        if q:x.update(correct=k,tested=q)
        d['logs'  if a else 'tasks'].append(x)
    return d,row[3]

def number(x,maxval):
    if type(x)!=int or not 1<=x<=maxval:raise ValueError('Invalid minutes')
    return x

def string(x):
    if not isinstance(x,str) or len(x)>5000:raise ValueError('Invalid text')
    return x

def save(db,w,d,rev):
    if w not in ('personal','demo') or d['workspace']!=w:raise ValueError('Switch to the matching workspace first.')
    r=d.get('read')
    if r is not None:
        if r['answer'] not in ['a','b','c']:raise ValueError('Invalid answer')
        string(r['reason'])
    from rewards import validate
    validate(d)
    with db:
        db.execute('BEGIN IMMEDIATE')
        if load(db,w)[1]!=rev:raise ValueError('Workspace changed. Refresh first.')
        db.execute('INSERT INTO workspace VALUES(?,?,?,?,?) ON CONFLICT(name) DO UPDATE SET daily=excluded.daily,proposal=excluded.proposal,reading=excluded.reading,rev=excluded.rev',
                   (w,number(d['limit'],1440),string(d.get('proposal','')),json.dumps(r) if r else None,rev+1))
        db.execute('DELETE FROM profiles WHERE space=?',(w,))
        if 'profile' in d:db.execute('INSERT INTO profiles VALUES(?,?)',(w,json.dumps(d['profile'])))
        db.execute('DELETE FROM task WHERE space=?',(w,))
        for key in ['tasks','logs']:
            if not isinstance(d[key],list):raise ValueError('Expected list')
            for x in d[key]:
                done=key=='logs'
                due=None if done and not x.get('due') else date.fromisoformat(x['due']).isoformat()
                title=string(x['name']).strip()
                if not title:raise ValueError('Missing title')
                db.execute('INSERT INTO task VALUES(NULL,?,?,?,?,?,?,?,?,?,?,?)',(w,title,number(x['min'],5000),due,
                    number(x['actual'],10000) if done else None,string(x.get('note','')),date.fromisoformat(x['date']).isoformat() if done else None,*results(x),x.get('campus') if done else None))

def factor(logs):
    if len(logs)<3:return 1.
    slope=sum(x['min']*x['actual'] for x in logs)/sum(x['min']**2 for x in logs)
    return min(2.,max(.5,slope))

def plan(d):
    days={(date.today()+timedelta(days=i)).isoformat():0 for i in range(7)}
    result=[]
    f=factor(d['logs'])
    for x in sorted(d['tasks'],key=lambda t:t['due']):
        total=left=int(x['min']*f+.5)
        row={'Task':x['name'],'Due':x['due'],'Minutes':total}
        for day in days:
            m=min(left,d['limit']-days[day]) if day<=x['due'] else 0
            days[day]+=m
            left-=m
            row[day[5:]]=m
        row['Unscheduled']=left
        result.append(row)
    return result
