import streamlit as st
import requests,time,json,sqlite3
from pathlib import Path
from engine import *
ROOT=Path(__file__).parent
st.set_page_config(page_title='Crypto AI Research Lab',layout='wide'); st.title('Crypto AI Research Lab'); st.caption('Experimental paper research • Binance spot USDT direction, not Kalshi settlement • Eastern time')
config=json.loads((ROOT/'thresholds.json').read_text()); hist=pd.read_csv(ROOT/'historical.csv'); hist['accuracy %']=hist.accuracy*100

@st.cache_data(ttl=10)
def live(coin):
 r=requests.get('https://data-api.binance.vision/api/v3/klines',params={'symbol':coin+'USDT','interval':'1m','limit':1000},timeout=10);r.raise_for_status();d=pd.DataFrame(r.json()).iloc[:,:6];d.columns=['t','o','h','l','c','v'];d=d.astype(float);d.index=pd.to_datetime(d.t,unit='ms',utc=True);d=d[d.t+60000<=time.time()*1000];
 if len(d)<100 or time.time()-d.index[-1].timestamp()>150 or not (d.index.to_series().diff().dropna()==pd.Timedelta(minutes=1)).all(): raise ValueError('Stale or incomplete feed')
 return d
@st.fragment(run_every='10s')
def panel():
 now=int(time.time()); st.subheader('Live paper signals'); rows=[]; feeds={}
 for coin in COINS:
  try: feeds[coin]=live(coin)
  except Exception as e: st.warning(f'{coin}: {e}')
 with sqlite3.connect(ROOT/'research.sqlite',timeout=20) as db:
  db.execute('create table if not exists predictions(coin text,h integer,start integer,bot text,signal integer,price real,actual integer,primary key(coin,h,start,bot))')
  for coin,d in feeds.items():
   for h,start,bot,price in db.execute('select h,start,bot,price from predictions where coin=? and actual is null',(coin,)).fetchall():
    end=pd.to_datetime(start+h*60-60,unit='s',utc=True)
    if end in d.index: db.execute('update predictions set actual=? where coin=? and h=? and start=? and bot=?',(int(d.loc[end,'c']>price),coin,h,start,bot))
   if 'BTC' not in feeds: continue
   for h in (5,15):
    start=now//(h*60)*(h*60); stamp=pd.to_datetime(start-60,unit='s',utc=True); label=pd.to_datetime(start,unit='s',utc=True).tz_convert('America/New_York').strftime('%I:%M %p'); remain=start+h*60-now
    if stamp not in d.index or stamp not in feeds['BTC'].index: continue
    x=inputs(d.loc[:stamp],feeds['BTC'].loc[:stamp]).tail(1)
    for bot,s in signals(x,config[coin][str(h)]).items():
     if not np.isfinite(x[bot].iloc[0]): continue
     s=int(s[0]); rec=db.execute('select signal from predictions where coin=? and h=? and start=? and bot=?',(coin,h,start,bot)).fetchone()
     if rec is None and 0<=time.time()-start<60:
      db.execute('insert or ignore into predictions values(?,?,?,?,?,?,NULL)',(coin,h,start,bot,s,float(d.loc[stamp,'c'])));rec=(s,)
     rows.append({'Coin':coin,'Minutes':h,'Start ET':label,'Remaining':f'{remain//60}:{remain%60:02d}','Bot':bot,'Signal':{1:'UP',-1:'DOWN',0:'NO TRADE'}[rec[0] if rec else s],'Status':'Recorded' if rec else 'Recovered — not scored'})
  history=pd.read_sql_query('select * from predictions',db)
 if rows:
  df=pd.DataFrame(rows)
  for h in (5,15):
   st.markdown(f"### {h}-minute predictions")
   part=df[df.Minutes==h]
   if part.empty:
    st.info('Waiting for current interval data.'); continue
   first=part.iloc[0]
   st.caption(f"Start: {first['Start ET']}  •  Time remaining: {first['Remaining']}  •  Eastern time")
   cols=st.columns(5)
   for col,name in zip(cols,['Coin','Momentum','Reversal','Cross-Crypto','Consensus']): col.markdown(f'**{name}**')
   for coin in COINS:
    cols=st.columns(5); cols[0].markdown(f'**{coin}**')
    for col,bot in zip(cols[1:],['Momentum','Reversal','Cross-crypto']):
     match=part[(part.Coin==coin)&(part.Bot==bot)]
     if match.empty:
      col.caption('N/A' if coin=='BTC' and bot=='Cross-crypto' else 'Waiting'); continue
     r=match.iloc[0]; color={'UP':'green','DOWN':'red','NO TRADE':'gray'}[r.Signal]
     col.markdown(f':{color}-background[**{r.Signal}**]')
     if r.Status!='Recorded': col.caption('Recovered • not scored')
    votes=part[part.Coin==coin]; expected=2 if coin=='BTC' else 3
    if len(votes)!=expected: cols[4].caption('Waiting')
    else:
     up=int((votes.Signal=='UP').sum()); down=int((votes.Signal=='DOWN').sum())
     signal='UP' if up>=2 else 'DOWN' if down>=2 else 'NO TRADE'
     color={'UP':'green','DOWN':'red','NO TRADE':'gray'}[signal]
     cols[4].markdown(f':{color}-background[**{signal}**]')
     cols[4].caption(f'{max(up,down)}/{expected} agree' if signal!='NO TRADE' else 'No majority')
     if not (votes.Status=='Recorded').all(): cols[4].caption('Recovered • not scored')
   st.divider()
 else:
  st.info('Waiting for live market data and interval signals.')
 st.subheader('Consensus forward accuracy')
 consensus=[]
 for (coin,h,start),g in history.groupby(['coin','h','start']):
  expected=2 if coin=='BTC' else 3
  if len(g)!=expected or g.actual.isna().any() or g.actual.nunique()!=1: continue
  up=int((g.signal==1).sum()); down=int((g.signal==-1).sum()); votes=max(up,down)
  if votes<2: continue
  consensus.append(dict(coin=coin,h=h,agreement=f'{votes}/{expected}',correct=int((up>down)==bool(g.actual.iloc[0]))))
 if consensus:
  cs=pd.DataFrame(consensus).groupby(['coin','h','agreement']).correct.agg(['size','sum','mean']).reset_index(); cs.columns=['Coin','Minutes','Agreement','Signals','Correct','Accuracy']; cs.Accuracy*=100; st.dataframe(cs,hide_index=True)
 else: st.info('Waiting for settled intervals with at least two agreeing recorded bots.')
 st.caption('Consensus uses existing recorded votes, including prior history. Agreement is not a probability.')
 st.subheader('Forward accuracy leaderboard'); settled=history[history.actual.notna()].copy(); settled['active']=settled.signal!=0; settled['correct']=settled.active & ((settled.signal>0)==settled.actual); summary=settled.groupby(['coin','h','bot']).agg(total=('signal','size'),signals=('active','sum'),correct=('correct','sum')).reset_index(); summary['accuracy %']=100*summary.correct/summary.signals.replace(0,np.nan); st.dataframe(summary,hide_index=True); st.download_button('Export forward history',history.to_csv(index=False),'research_history.csv'); st.caption('Keep app open to capture new intervals. Cloud storage may reset; export regularly. Missing settlements are not scored.')
panel()
with st.expander("Historical holdout results"):
 st.dataframe(hist.drop(columns="accuracy"),hide_index=True)
