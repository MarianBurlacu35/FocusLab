from datetime import date,timedelta
import pandas as pd
import streamlit as st
from xp import points

def frame(logs,days):
    rows=[]
    for x in logs:
        day=date.fromisoformat(x['date'])
        if day>date.today() or days and day<date.today()-timedelta(days=days-1):continue
        rows.append(dict(Date=day.isoformat(),Minutes=x['actual'],Planned=x['min'],XP=sum(points(x).values()),
                         Grade=x.get('grade'),Correct=x.get('correct',0),Tested=x.get('tested',0),
                         Campus=x.get('campus') or 'Unassigned',Error=abs(x['min']-x['actual'])))
    return pd.DataFrame(rows)

def show(d):
    st.subheader('Learning dashboard')
    a,b=st.columns(2)
    days=a.selectbox('Period',[7,30,90,0],index=1,format_func=lambda x:f'Last {x} days' if x else 'All history')
    df=frame(d['logs'],days)
    if df.empty:
        st.info('No completed sessions here. Log a task or try the demo workspace.')
        return
    campus=b.selectbox('Campus filter',['All']+sorted(df.Campus.unique()))
    if campus!='All':df=df[df.Campus==campus]
    tested=df.Tested.sum()
    metrics=st.columns(4)
    metrics[0].metric('Study time',f'{df.Minutes.sum()//60}h {df.Minutes.sum()%60}m')
    metrics[1].metric('Recall',f'{df.Correct.sum()/tested:.0%}' if tested else '—')
    metrics[2].metric('Mean grade',f'{df.Grade.mean():.2f}/10' if df.Grade.count() else '—')
    metrics[3].metric('XP earned',int(df.XP.sum()))
    st.caption(f'{len(df)} sessions · {df.Date.nunique()} active days · {tested} questions · {df.Grade.count()} grades · mean absolute planning error {df.Error.mean():.1f} min')
    daily=df.groupby('Date')[['Planned','Minutes','XP','Correct','Tested']].sum()
    st.markdown('**Estimated and actual minutes · completed tasks only**')
    st.bar_chart(daily[['Planned','Minutes']],stack=False,color=['#90bcd7','#efaa76'])
    a,b=st.columns(2)
    a.markdown('**Cumulative XP in selection**')
    a.line_chart(daily.XP.cumsum(),color='#65cdb2')
    b.markdown('**Minutes per campus**')
    b.bar_chart(df.groupby('Campus').Minutes.sum(),horizontal=True,color='#edac7a')
    if tested:
        daily['Recall %']=(100*daily.Correct/daily.Tested.where(daily.Tested>0)).round(1)
        st.markdown('**Daily recall · percentage of questions answered correctly**')
        st.bar_chart(daily['Recall %'].dropna())
    st.download_button('Download daily totals',daily.to_csv().encode('utf-8-sig'),'FocusLab_daily.csv','text/csv')
