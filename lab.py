import json
from datetime import date,timedelta
import streamlit as st
import pandas as pd
from model import ROOT,split,fit,predict,inputs
from coach import suggestions
import numpy as np

@st.cache_resource
def train_models():
    x,y,g,tr,te=split()
    return {name:fit(name,x[tr],y[tr]) for name in ['Ridge','Forest','Boosting']}

def show(d,commit,v):
    st.subheader('Your next study session')
    st.caption('Local rules based on your log. Suggestions are optional. The research dataset below never scores your personal records.')
    due=st.date_input('Plan selected activities for',date.today()+timedelta(days=1),min_value=date.today(),key='coachdate'+d['workspace'])
    for i,(title,why,mins) in enumerate(suggestions(d)):
        with st.container(border=True):
            st.markdown(f'**{title} · {mins} min**')
            st.write(why)
            exists=any(x['name']==title for x in d['tasks'])
            if st.button('Already in plan' if exists else 'Add to plan',key=f"coach{d['workspace']}-{v}-{i}",disabled=exists):
                d['tasks'].append(dict(name=title,min=mins,due=due.isoformat()))
                commit(d)
    st.divider()
    st.subheader('Research lab · university completion')
    st.caption('UCI 697 · Portuguese undergraduate programmes. Exploratory scenarios only. No validation on TUIASI master’s students. This estimates a share of passed modules, not a probability of graduation.')
    meta=json.loads((ROOT/'summary.json').read_text())
    scores=pd.read_csv(ROOT/'scores.csv')
    st.write(f"Selected by grouped validation MAE: **{meta['selected']}**. Training: {meta['train']} records. Test: {meta['test']} records from four separate programmes.")
    st.dataframe(scores.round(3),hide_index=True)
    st.caption('MAE and RMSE in percentage points, lower is better. R² is unitless. No student identity, grades or journal entries are sent externally.')
    with st.expander('Compare a fictional first semester'):
        n=st.slider('Enrolled modules',1,26,6)
        k=st.slider('Passed modules',0,n,min(5,n))
        x=inputs(np.array([n]),np.array([k]))
        results={'Previous term':100*k/n}
        for name,model in train_models().items():
            results[name]=float(predict(model,x)[0])
        st.write('Estimated percentage of second-term modules passed')
        st.bar_chart(pd.DataFrame({'Percent':results}),horizontal=True)
        st.caption(' · '.join(f'{key}: {value:.1f}%' for key,value in results.items()))
        st.caption('Conditional on enrolment in both terms. Scenarios stay in this session. The spread between models is not a confidence interval.')
    st.markdown('[Dataset · Realinho et al. (2021)](https://doi.org/10.24432/C5MC89) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · Five columns retained, ratios calculated locally.')
    with st.expander('Extended validation · 17 programmes'):
        st.markdown('**Can a model transfer to a programme excluded from training?**')
        st.caption('Each programme is held out once. Every eligible row contributes exactly one prediction per method. This reuses the benchmark cohort and is separate from the four-programme test above.')
        table=pd.read_csv(ROOT/'validation.csv')
        st.dataframe(table.round(3),hide_index=True)
        st.caption('Macro MAE gives equal weight to each programme. P90 is the 90th percentile of absolute error. Over20 counts errors above 20 percentage points.')
        detail=pd.read_csv(ROOT/'programme_metrics.csv')
        chosen=st.selectbox('Inspect errors by programme',table.model.tolist(),index=1)
        subset=detail[detail.model==chosen].set_index('programme')
        subset.index=subset.index.astype(str)
        st.bar_chart(subset.mae,horizontal=True)
        st.dataframe(subset.round(2))
        st.download_button('Download programme metrics',detail.to_csv(index=False),'programme_metrics.csv','text/csv')
