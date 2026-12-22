"""Leave one degree programme out; fixed estimators from the original benchmark."""
import numpy as np
import pandas as pd
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.metrics import r2_score
from model import ROOT,models,fit,predict,dataset

def run():
    x,y,g=dataset()
    names=list(models())
    oof={k:np.full(len(y),np.nan) for k in names}
    folds=[]
    seen=np.zeros(len(y))
    for tr,te in LeaveOneGroupOut().split(x,y,g):
        assert not set(g[tr]).intersection(g[te])
        seen[te]+=1
        for k in names:
            pred=predict(fit(k,x[tr],y[tr]),x[te])
            oof[k][te]=pred
            folds.append(dict(programme=g[te[0]],n=len(te),model=k,mae=abs(pred-y[te]).mean(),bias=(pred-y[te]).mean()))
    assert np.all(seen==1)
    f=pd.DataFrame(folds)
    f.to_csv(ROOT/'programme_metrics.csv',index=False)
    rows=[]
    for k,p in oof.items():
        assert np.isfinite(p).all() and (p>=0).all() and (p<=100).all()
        errors=abs(p-y)
        rows.append(dict(model=k,MAE=errors.mean(),RMSE=np.sqrt(np.mean(errors**2)),R2=r2_score(y,p),macro_MAE=f.loc[f.model==k,'mae'].mean(),P90=np.percentile(errors,90),over20=(errors>20).sum()))
    result=pd.DataFrame(rows)
    result.to_csv(ROOT/'validation.csv',index=False)
    pd.DataFrame(dict(programme=g,actual=y,**oof)).to_csv(ROOT/'predictions.csv',index=False)
    print(result.round(4).to_string(index=False))
    print(f[f.model=='Previous term'].sort_values('mae').iloc[[0,-1]])
if __name__=='__main__':run()
