"""Predict next-term completion, using strictly first-term counts."""
from pathlib import Path
import json
import pandas as pd
import numpy as np
from sklearn.model_selection import GroupKFold,GroupShuffleSplit
from sklearn.ensemble import RandomForestRegressor,GradientBoostingRegressor
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error,mean_squared_error,r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.base import clone

ROOT=Path(__file__).resolve().parent/'research'
def inputs(units,passed):
    return np.column_stack([units,passed,passed/units])

def dataset():
    raw=pd.read_csv(ROOT/'cohort.csv')
    if raw.isna().any().any() or not (raw.passed.between(0,raw.units)&raw.next_passed.between(0,raw.next_units)).all():
        raise ValueError('Unexpected counts')
    df=raw[(raw.units>0)&(raw.next_units>0)]
    return inputs(df.units,df.passed),100*(df.next_passed/df.next_units).to_numpy(),df.course.to_numpy()

def models():
    return {'Median':DummyRegressor(strategy='median'),'Previous term':None,
            'Ridge':make_pipeline(StandardScaler(),Ridge(alpha=10)),
            'Forest':RandomForestRegressor(n_estimators=100,min_samples_leaf=15,random_state=42),
            'Boosting':GradientBoostingRegressor(loss='absolute_error',n_estimators=60,max_depth=2,min_samples_leaf=20,random_state=42)}

def predict(model,x):
    return np.clip(x[:,2]*100 if model is None else model.predict(x),0,100)

def fit(name,x,y):
    base=models()[name]
    return None if base is None else clone(base).fit(x,y)

def split():
    x,y,g=dataset()
    train,test=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42).split(x,y,g))
    assert not set(g[train])&set(g[test])
    return x,y,g,train,test

def run():
    x,y,g,tr,te=split()
    scores={}
    for name in models():
        oof=np.zeros(len(tr))
        for a,b in GroupKFold(5).split(x[tr],y[tr],g[tr]):
            oof[b]=predict(fit(name,x[tr[a]],y[tr[a]]),x[tr[b]])
        scores[name]=float(mean_absolute_error(y[tr],oof))
    best=min(scores,key=scores.get)
    rows=[]
    for name in models():
        pred=predict(fit(name,x[tr],y[tr]),x[te])
        rows.append(dict(Model=name,CV_MAE=scores[name],Test_MAE=mean_absolute_error(y[te],pred),Test_RMSE=mean_squared_error(y[te],pred)**.5,R2=r2_score(y[te],pred)))
        if name==best:
            pd.DataFrame(dict(course=g[te],actual=y[te],predicted=pred,error=abs(pred-y[te]))).to_csv(ROOT/'holdout.csv',index=False)
    pd.DataFrame(rows).to_csv(ROOT/'scores.csv',index=False)
    info=dict(selected=best,train=len(tr),test=len(te),train_groups=sorted(set(g[tr].tolist())),test_groups=sorted(set(g[te].tolist())))
    (ROOT/'summary.json').write_text(json.dumps(info,indent=2))
    print(info);print(pd.DataFrame(rows).round(3))
if __name__=='__main__':run()
