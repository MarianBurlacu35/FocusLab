"""Rebuild the reduced dataset from the UCI archive. No network access at app start."""
from pathlib import Path
import hashlib,sys
import pandas as pd
def prepare(source):
    raw=pd.read_csv(source,sep=';')
    cols=['Course']+[f'Curricular units {term} sem ({x})' for term in ('1st','2nd') for x in ('enrolled','approved')]
    df=raw[cols].copy()
    df.columns=['course','units','passed','next_units','next_passed']
    assert df.notna().all().all() and (df>=0).all().all()
    assert (df.passed<=df.units).all() and (df.next_passed<=df.next_units).all()
    folder=Path(__file__).parent/'research'
    df.to_csv(folder/'cohort.csv',index=False)
    (folder/'source.sha256').write_text(hashlib.sha256(Path(source).read_bytes()).hexdigest()+'  uci697.zip\n')
if __name__=='__main__':prepare(sys.argv[1])
