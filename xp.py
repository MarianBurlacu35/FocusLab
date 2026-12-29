"""XP is derived from completed records, never from a UI event."""
def threshold(level):
    return (level-1)*(100+2*(level-2))

def progress(total):
    level=max(i for i in range(1,101) if threshold(i)<=total)
    if level==100:return level,1.,0
    gap=threshold(level+1)-total
    return level,1-gap/(threshold(level+1)-threshold(level)),gap

def results(record):
    g=record.get('grade')
    k=record.get('correct',0)
    n=record.get('tested',0)
    if type(k)!=int or type(n)!=int or not 0<=k<=n<=1000:
        raise ValueError('Correct answers must be between zero and the number tested.')
    if g is not None and (type(g) not in [int,float] or not 1<=g<=10):
        raise ValueError('Grade must be between 1 and 10.')
    return g,k,n

def points(record):
    grade,k,n=results(record)
    return dict(Time=min(180,record['actual']),Completion=10,
                Recall=round(4*min(k,10)*k/n) if n else 0,
                Grade=round(5*grade) if grade else 0)
