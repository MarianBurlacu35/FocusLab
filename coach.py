from datetime import date,timedelta
from core import plan,factor

def suggestions(d):
    logs=d['logs']
    out=[]
    def add(title,why,minutes):
        out.append((title,why,min(minutes,d['limit'])))
    deadline=(date.today()+timedelta(days=6)).isoformat()
    overflow=sum(row['Unscheduled'] for row in plan(d) if row['Due']<=deadline)
    if overflow:
        add('Review deadlines',f'{overflow} minutes cannot fit before your deadlines. Reschedule one task or ask for an extension before adding more work.',10)
    quizzes=[x for x in logs if x.get('tested',0)>0][-5:]
    tested=sum(x['tested'] for x in quizzes)
    if tested:
        ratio=sum(x['correct'] for x in quizzes)/tested
        if ratio<.8:
            add('Retry missed questions',f'{ratio:.0%} correct across {tested} questions in your last {len(quizzes)} checks. Explain each error before retrying.',20)
        else:
            add('Test transfer with a new example',f'{ratio:.0%} correct across {tested} questions. Solve a different problem without notes.',25)
    else:add('Run a five-question self-check','No scored practice yet. Record attempts and correct answers when you finish.',15)
    grades=[x['grade'] for x in logs if x.get('grade') is not None][-3:]
    if grades and grades[-1]<7:
        add('Review your last graded task',f'Last grade: {grades[-1]:g}/10. Identify one error and write a corrected solution.',20)
    if len(logs)>=3 and factor(logs)>1.15:
        add('Split one large assignment',f'Your effort multiplier is {factor(logs):.2f}×. The planner already adjusts duration. Break the work into shorter parts.',10)
    if len(logs)<3:
        add('Time a practice session',f'{len(logs)} of 3 initial sessions logged. Estimate before starting, then record actual minutes.',25)
    return out
