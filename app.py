from core import connect,load,save,plan,factor
import streamlit as st
from pathlib import Path
from datetime import date,timedelta
import json
st.set_page_config(page_title='FocusLab',layout='wide')
w=st.sidebar.radio('Workspace',['personal','demo'])
db=connect(Path(__file__).with_name('focuslab.db'))
d,v=load(db,w)
if w=='demo' and not v:
    d['tasks']=[dict(name='Read an AI paper',min=45,due=date.today().isoformat())]
    d['logs']=[dict(name='Practice '+str(i),min=i*20,actual=i*25,note='Review',date=date.today().isoformat()) for i in range(1,4)]
    save(db,w,d,v);d,v=load(db,w)
db.close()
def commit(data):
    db=connect(Path(__file__).with_name('focuslab.db'))
    try:save(db,w,data,v)
    except ValueError as err:st.error(str(err));st.stop()
    finally:db.close()
    st.rerun()
st.html("""<style>
[data-testid="stAppDeployButton"]{display:none}
.block-container{padding-top:3.7rem;max-width:1260px}
[data-testid="stMetric"],[data-testid="stForm"]{background:#20263a;border:1px solid #393e52;border-radius:18px;padding:16px}
.stButton button,.stFormSubmitButton button{border-radius:24px}
</style>""")
# Primary navigation: the assistant is a dedicated chat workspace.
from assistant_ui import CHAT_ROUTE, show as show_assistant
if st.session_state.get(CHAT_ROUTE,False):
    if st.sidebar.button("← Înapoi la FocusLab",width="stretch",key="assistant_sidebar_back"):
        st.session_state[CHAT_ROUTE]=False
        st.rerun()
    if st.button("← Înapoi la FocusLab",key="assistant_main_back"):
        st.session_state[CHAT_ROUTE]=False
        st.rerun()
    show_assistant(d,commit)
    st.stop()
nav_left,nav_right=st.columns([1.2,2])
with nav_left:
    if st.button("💬 Chat cu asistentul personal",type="primary",width="stretch",key="assistant_main_open"):
        st.session_state[CHAT_ROUTE]=True
        st.rerun()
with nav_right:
    st.caption("Întrebări, rezumate și teste din materialele tale · AI local")
if st.sidebar.button("💬 Asistent personal",type="primary",width="stretch",key="assistant_sidebar_open"):
    st.session_state[CHAT_ROUTE]=True
    st.rerun()
from rewards import CITIES,COLORS,SHOP,stats
from xp import points,progress,threshold
logs=d['logs']
info=stats(logs)
pref=d.setdefault('profile',{})
owned=pref.setdefault('owned',[])
balance=info['coins']-sum(SHOP[x] for x in owned)
home=pref.get('campus',CITIES[0])
with st.sidebar:
    st.header('Campus club')
    st.caption(f"Level {info['level']} · {max(balance,0)} coins · {info['streak']} day streak")
    with st.expander('Daily goal'):
        target=st.number_input('Minutes per day',5,360,pref.get('goal',30),key='goal'+w+str(v))
        if st.button('Save goal'):
            pref['goal']=target
            commit(d)
    st.caption('This week · 180 minutes')
    st.progress(min(1.,info['week']/180),text=f"{info['week']} / 180 min")
    with st.expander('Avatar & souvenir shop'):
        st.caption('1 coin per 10 XP. Corrections can reduce the balance. Purchased items stay unlocked.')
        for name,cost in SHOP.items():
            if name in owned:st.write('✓ '+name)
            elif st.button(f'{name} · {cost} coins',disabled=balance<cost,key=w+name+str(v)):
                owned.append(name)
                commit(d)
        with st.form('styles'+w+str(v)):
            city=st.selectbox('Starting scene',CITIES,index=CITIES.index(home))
            def color(key,extra,item):
                opts=list(COLORS)[:3]+([extra] if item in owned else [])
                default=pref.get(key,'Amber' if key=='hat' else 'Ocean')
                return st.selectbox(key.title(),opts,index=opts.index(default) if default in opts else 0)
            hat=color('hat','Lilac','Lilac hat')
            coat=color('coat','Mint','Mint jacket')
            lamp=st.checkbox('Street lantern',value=bool(pref.get('lamp')),disabled='Street lantern' not in owned)
            fire=st.checkbox('Fireflies',value=bool(pref.get('fire')),disabled='Firefly edition' not in owned and info['level']<10)
            st.caption('Fireflies are also free at level 10.')
            if st.form_submit_button('Apply style'):
                pref.update(campus=city,hat=hat,coat=coat,lamp=lamp,fire=fire)
                commit(d)
style=dict(index=CITIES.index(home),coat=COLORS[pref.get('coat','Ocean')],hat=COLORS[pref.get('hat','Amber')],decor=bool(pref.get('lamp')) and 'Street lantern' in owned,premium=bool(pref.get('fire')) and ('Firefly edition' in owned or info['level']>=10))
scene=Path(__file__).with_name('lake.html').read_text(encoding='utf-8')
st.iframe(scene.replace('/*STYLE*/'+scene.split('/*STYLE*/')[1].split(';')[0],json.dumps(style)),height=578)
with st.sidebar.expander(f"INGENIUM passport · {len(info['stamps'])}/10 stamps · {sum(info['badges'].values())} active badges"):
    st.caption('Log 15+ minutes in one task and select its city to earn a stamp. Scene switching is independent of task logging.')
    st.write('  •  '.join(('✓ ' if city in info['stamps'] else '○ ')+city for city in CITIES))
    st.write('  •  '.join(('★ ' if won else '☆ ')+label for label,won in info['badges'].items()))
    st.caption('Daily and weekly goals use local calendar days. Coins and badges are recalculated from saved work.')

logs=d['logs']
from xp import points,progress,threshold
scores=[points(x) for x in logs]
total=sum(sum(x.values()) for x in scores)
level,ratio,remaining=progress(total)
st.progress(ratio,text=f"Level {level} / 100   ·   {total:,} XP   ·   "+(f"{remaining} XP to level {level+1}" if remaining else "Maximum level"))
with st.sidebar.expander("Learning passport · XP details & grades"):
    st.caption("Self-reported · 1 XP per logged minute (up to 180 per task), 10 per completion, up to 40 for recall and 50 for a grade. The timer alone gives no points.")
    st.caption("Recall XP = 4 × correct answers (capped at 10) × accuracy, rounded. Grade XP = 5 × grade, rounded. Each activity has one editable result. Corrections can lower XP.")
    if logs:
        st.dataframe([dict(Task=x['name'],Date=x['date'],**y,XP=sum(y.values())) for x,y in zip(logs,scores)],hide_index=True)
        edit=st.selectbox('Add a late grade or correct a result',range(len(logs)-1,-1,-1),format_func=lambda i:f"{i+1} · {logs[i]['name']} · {logs[i]['date']}",key='edit'+w+str(v))
        old=logs[edit]
        with st.form('update'+w+str(v)+'_'+str(edit)):
            grade=st.number_input('Grade out of 10 · clear to remove',1.,10.,value=old.get('grade'),step=0.1)
            tested=st.number_input('Questions attempted',0,1000,old.get('tested',0))
            correct=st.number_input('Correct answers',0,1000,old.get('correct',0))
            if st.form_submit_button('Update result'):
                if correct>tested:st.error('Correct answers exceed attempts.')
                else:
                    old.update(grade=grade,correct=correct,tested=tested)
                    commit(d)
    st.dataframe([{'Level':i,'Total XP needed':threshold(i),'Status':'Unlocked' if level>=i else 'Upcoming'} for i in range(1,101)],height=190,hide_index=True)

with st.sidebar:
    limit=st.number_input('Planning capacity (min/day)',1,1440,d['limit'],key=w+'limit'+str(v))
    if st.button('Update capacity',key='cap'+w+str(v)):commit(dict(d,limit=limit))
today,p,u,h,l,j,r=st.tabs(['Today','Weekly plan','Reading studio','Dashboard','Suggestions','Journal','Workshop'])
with today:
    from daily import show as daily_view
    daily_view(d,commit,v)
with p:
    with st.form('add'+w+str(v),clear_on_submit=True):
        title=st.text_input('Task')
        m=st.number_input('Estimated minutes',1,5000,45)
        due=st.date_input('Due',date.today()+timedelta(days=1))
        if st.form_submit_button('Add task') and title.strip():
            d['tasks'].append(dict(name=title,min=m,due=due.isoformat()));commit(d)
    rows=plan(d)
    if rows:
        st.dataframe(rows,hide_index=True)
        if any(x['Unscheduled'] and x['Due']<=(date.today()+timedelta(days=6)).isoformat() for x in rows):st.warning('Some work cannot fit before its deadline.')
        st.caption('Daily columns show minutes. Tasks due later may extend beyond this week.')
        with st.form('finish'+w+str(v)):
            idx=st.selectbox('Task to log',range(len(rows)),format_func=lambda i:str(i+1)+' · '+d['tasks'][i]['name'])
            campus=st.selectbox('Session city · select the scene you studied in',[None]+CITIES,format_func=lambda x:x or 'No stamp')
            actual=st.number_input('Actual minutes',1,10000,45)
            tested=st.number_input('Self-check questions attempted · optional',0,1000,0)
            correct=st.number_input('Correct answers · optional',0,1000,0)
            grade=st.number_input('Grade · optional (1–10)',1.,10.,value=None,step=0.1)
            note=st.text_area('What will you change next time?',max_chars=600)
            if st.form_submit_button('Complete & reflect'):
                if correct>tested:
                    st.error('Correct answers exceed attempts.')
                    st.stop()
                logs.append(dict(d['tasks'].pop(idx),campus=campus,actual=actual,note=note,grade=grade,correct=correct,tested=tested,date=date.today().isoformat()));commit(d)
            if st.form_submit_button('Remove task'):d['tasks'].pop(idx);commit(d)
with u:
    import studio
    studio.show(d,commit)
with h:
    import dashboard
    dashboard.show(d)
with l:
    from lab import show
    show(d,commit,v)
with j:
    st.subheader('Estimated vs actual minutes')
    if logs:
        st.bar_chart([{'Estimate':x['min'],'Actual':x['actual']} for x in logs])
        st.dataframe(logs,hide_index=True)
    st.caption('Planning accuracy uses earlier tasks to estimate the next one.')
    if len(logs)>3:
        for label,adaptive in [('Original',False),('Adaptive',True)]:
            errors=[abs(x['actual']-int(x['min']*(factor(logs[:i]) if adaptive else 1)+.5)) for i,x in enumerate(logs) if i>=3]
            st.write(f'{label} MAE · {sum(errors)/len(errors):.2f} min on {len(errors)} tasks')
    else:st.info('Complete four tasks to compare errors.')
with r:
    st.subheader('Critical reading · fictional study')
    st.write('Twenty volunteers repeated a quiz after using a planner. Scores rose from 65% to 77%. What follows?')
    old=d.get('read',{})
    options=['The planner caused the gain','Scores rose but the cause is uncertain','Everyone will improve']
    with st.form('read'+w+str(v)):
        choice=st.radio('Conclusion',options,index='abc'.index(old.get('answer','a')))
        reason=st.text_area('Suggest a better test',old.get('reason',''),max_chars=700)
        proposal=st.text_area('With a partner, propose a change for FOCUS and a way to measure it',d['proposal'],max_chars=1200)
        if st.form_submit_button('Save workshop'):commit(dict(d,read=dict(answer='abc'[options.index(choice)],reason=reason),proposal=proposal))
    if old:st.info(('Correct. ' if old['answer']=='b' else 'Reconsider. ')+'Practice may explain the increase. Compare randomized groups using equivalent new questions.')

@st.dialog('Data settings')
def data_settings():
    st.caption('Planner export/import excludes assistant documents, chats and tests. Export those separately from the assistant screen.')
    st.download_button('Export planner JSON',json.dumps(d,ensure_ascii=False,indent=2),w+'.json','application/json')
    f=st.file_uploader('Import FocusLab JSON',type='json',key=w)
    if f and st.checkbox('Replace current workspace',key=w+str(v)) and st.button('Import'):
        try:commit(json.loads(f.getvalue()))
        except (ValueError,TypeError,KeyError,AttributeError,OverflowError):st.error('Invalid file or wrong workspace. No changes saved.')
    with st.expander('Remove workspace data'):
        st.warning('Export first. Reset removes the active workspace, including rewards, assistant documents, chats and tests. Demo will regenerate.')
        if st.checkbox('Reset '+w,key='erase'+w+str(v)) and st.button('Confirm reset',key='confirm'+w+str(v)):
            from assistant_engine import StudyStore
            StudyStore(Path(__file__).with_name('focuslab.db'))
            db=connect(Path(__file__).with_name('focuslab.db'))
            with db:
                db.execute('BEGIN IMMEDIATE')
                if load(db,w)[1]!=v:
                    st.error("Refresh before resetting.")
                    st.stop()
                for table in ('profiles','task'):
                    db.execute('DELETE FROM '+table+' WHERE space=?',(w,))
                db.execute('DELETE FROM workspace WHERE name=?',(w,))
                for table in ('study_materials','study_messages','study_tests'):
                    db.execute('DELETE FROM '+table+' WHERE space=?',(w,))
            db.close()
            for k in ('assistant_scope_', 'assistant_cache_', 'assistant_pending_', 'assistant_confirm_clear_'):
                st.session_state.pop(k+w,None)
            st.rerun()
if st.sidebar.button('Data settings'):
    data_settings()
st.divider()
for policy in Path(__file__).with_name('policies.md').read_text(encoding='utf-8').split('\n---\n'):
    heading,body=policy.strip().split('\n',1)
    with st.expander(heading.strip('# ')):
        st.markdown(body)
