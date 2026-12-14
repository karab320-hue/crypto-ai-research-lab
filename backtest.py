from engine import *
import glob,json,sys
from pathlib import Path
root=Path(sys.argv[1] if len(sys.argv)>1 else '/mnt/data'); out=Path(__file__).parent
def load(coin):
 files=sorted(root.glob(f'{coin}USDT-1m-*.zip')) or sorted(p for p in root.glob(f'{coin}USDT-1m-*.csv') if '(' not in p.name)
 d=pd.concat([pd.read_csv(p,header=None,usecols=range(6),names=['t','o','h','l','c','v']) for p in files]); d.index=pd.to_datetime(d.t,unit='us' if d.t.iloc[0]>1e14 else 'ms',utc=True); return d.sort_index().loc[lambda x:~x.index.duplicated()]
b=load('BTC'); rows=[]; config={}
for coin in COINS:
 d=b if coin=='BTC' else load(coin); x=inputs(d,b); t=d.index.to_series(); config[coin]={}
 for h in (5,15):
  valid=((d.index.minute+1)%h==0)&(t.shift(-h)-t==pd.Timedelta(minutes=h))&(t-t.shift(60)==pd.Timedelta(minutes=60)); xx=x.loc[valid]; y=(d.c.shift(-h)>d.c).loc[xx.index]; cut=int(len(xx)*.8); train=xx.iloc[:cut-h]; test=xx.iloc[cut:]; actual=y.loc[test.index].to_numpy(); thresholds={k:float(train[k].abs().quantile(.5)) for k in x if not (coin=='BTC' and k=='Cross-crypto')}; config[coin][str(h)]=thresholds
  for k,s in signals(test,thresholds).items():
   active=s!=0; n=int(active.sum()); wins=int(((s[active]>0)==actual[active]).sum()); rows.append(dict(coin=coin,horizon=h,bot=k,total=len(test),signals=n,correct=wins,accuracy=wins/n if n else None))
 print(coin,flush=True)
(out/'thresholds.json').write_text(json.dumps(config)); pd.DataFrame(rows).to_csv(out/'historical.csv',index=False)
