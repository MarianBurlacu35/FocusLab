from datetime import date,timedelta
from collections import Counter
import streamlit as st

def revise(card,rating,today):
    stage=0 if rating=='Again' else min(5,card['stage']+1)
    delay=[1,2,4,7,14,30][stage]
    return dict(card,stage=stage,due=(today+timedelta(days=delay)).isoformat())

def check(pref):
    cards=pref.get('cards',[])
    if not isinstance(cards,list) or len(cards)>500:raise ValueError('Invalid deck')
    for card in cards:
        if not isinstance(card,dict) or any(not isinstance(card.get(k),str) or not 1<=len(card[k])<=600 for k in ('front','back')):raise ValueError('Invalid card')
        if type(card.get('stage'))!=int or not 0<=card['stage']<=5:raise ValueError('Invalid interval')
        date.fromisoformat(card['due'])
    if not isinstance(pref.get('memo',''),str) or len(pref.get('memo',''))>1500:raise ValueError('Invalid note')
    if type(pref.get('goal',30))!=int or not 5<=pref.get('goal',30)<=360:raise ValueError('Invalid goal')

def show(d,commit,v):
    pref=d['profile']
    cards=pref.setdefault('cards',[])
    now=date.today()
    key=d['workspace']+str(v)
    due=sorted([i for i,x in enumerate(cards) if x['due']<=now.isoformat()],key=lambda i:cards[i]['due'])
    mins=Counter()
    for x in d['logs']:mins[x['date']]+=x['actual']
    goal=pref.get('goal',30)
    done=mins[now.isoformat()]
    st.subheader(now.strftime('%A · %d %B'))
    st.progress(min(1.,done/goal),text=f'{done} / {goal} min today   ·   {len(due)} cards due   ·   {len(d["tasks"])} open tasks')
    days=[now-timedelta(days=i) for i in reversed(range(14))]
    cells=''
    for day in days:
        m=mins[day.isoformat()]
        color='#25304a' if not m else '#527b77' if m<goal else '#80d8b8'
        cells+=f'<div title="{day} · {m} min" style="flex:1;text-align:center;font-size:11px"><div style="background:{color};height:18px;border-radius:5px"></div>{day.day}</div>'
    st.html('<div style="display:flex;gap:4px">'+cells+'</div>')
    st.caption('Last 14 days · mint marks days that meet your current goal.')
    a,b=st.columns(2)
    with a:
        st.markdown('### Up next')
        if d['tasks']:
            task=min(d['tasks'],key=lambda t:t['due'])
            st.text(task['name'])
            st.caption(f"Due {task['due']} · {task['min']} min · Finish in Weekly plan")
        else:st.caption('Pick one thing to finish today.')
        with st.form('quick'+key,clear_on_submit=True):
            text=st.text_input('New task for today',max_chars=90)
            length=st.select_slider('Focus minutes',[10,15,25,45,50,60],value=25)
            if st.form_submit_button('Plan for today') and text.strip():
                d['tasks'].append(dict(name=text.strip(),min=length,due=now.isoformat()))
                commit(d)
        with st.form('memo'+key):
            note=st.text_area('Where should I start next time?',pref.get('memo',''),max_chars=1500)
            if st.form_submit_button('Save note'):
                pref['memo']=note
                commit(d)
    with b:
        st.markdown('### Daily recall')
        if due:
            idx=due[0]
            card=cards[idx]
            st.text(card['front'])
            if st.checkbox('Reveal answer',key='flip'+key):
                st.text(card['back'])
                for label in ('Again','Remembered'):
                    new=revise(card,label,now)
                    if st.button(label+' · '+new['due'],key=label+key):
                        cards[idx]=new
                        commit(d)
        elif cards:st.success('Caught up. Next review on '+min(x['due'] for x in cards))
        else:st.caption('Save a question and try to answer it from memory.')
        with st.form('card'+key,clear_on_submit=True):
            front=st.text_input('Question',max_chars=300)
            back=st.text_area('Answer',max_chars=600)
            if st.form_submit_button('Add flashcard',disabled=len(cards)>=500) and front.strip() and back.strip():
                cards.append(dict(front=front.strip(),back=back.strip(),stage=0,due=now.isoformat()))
                commit(d)
        if cards:
            with st.expander(f'Manage deck · {len(cards)}'):
                i=st.selectbox('Card',range(len(cards)),format_func=lambda i:cards[i]['front'],key='deck'+key)
                st.text(cards[i]['back'])
                if st.button('Delete selected card',key='delete'+key):
                    cards.pop(i)
                    commit(d)
