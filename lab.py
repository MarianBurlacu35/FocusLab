from datetime import date,timedelta
import streamlit as st
from coach import suggestions

def show(d,commit,v):
    st.subheader('Your next study session')

    due=st.date_input('Plan selected activities for',date.today()+timedelta(days=1),min_value=date.today(),key='coachdate'+d['workspace'])
    for i,(title,why,mins) in enumerate(suggestions(d)):
        with st.container(border=True):
            st.markdown(f'**{title} · {mins} min**')
            st.write(why)
            exists=any(x['name']==title for x in d['tasks'])
            if st.button('Already in plan' if exists else 'Add to plan',key=f"coach{d['workspace']}-{v}-{i}",disabled=exists):
                d['tasks'].append(dict(name=title,min=mins,due=due.isoformat()))
                commit(d)
