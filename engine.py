import numpy as np,pandas as pd
COINS=['BTC','ETH','SOL','XRP','DOGE','ZEC']
def inputs(d,b):
 c=d.c; r=c.pct_change(); e5=c.ewm(span=5,adjust=False).mean(); e20=c.ewm(span=20,adjust=False).mean(); scale=r.rolling(20).std().replace(0,np.nan); delta=c.diff(); gain=delta.clip(lower=0).rolling(14).mean(); loss=(-delta.clip(upper=0)).rolling(14).mean(); rsi=(gain-loss)/(gain+loss).replace(0,np.nan); span=(d.h-d.l).replace(0,np.nan); wick=(np.minimum(d.o,c)-d.l-(d.h-np.maximum(d.o,c)))/span; br=b.c.pct_change(5).reindex(d.index); own=c.pct_change(5)
 return pd.DataFrame({'Momentum':(e5/e20-1)/scale+rsi,'Reversal':-rsi+wick-own/(scale*5),'Cross-crypto':(br-own)/scale},index=d.index).replace([np.inf,-np.inf],np.nan)
def signals(x,thresholds):
 return {k:np.where(x[k]>v,1,np.where(x[k]<-v,-1,0)) for k,v in thresholds.items()}
