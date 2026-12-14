import streamlit as st
import requests,time,json,sqlite3
from pathlib import Path
from engine import *
ROOT=Path(__file__).parent
st.set_page_config(page_title='Crypto AI Research Lab',layout='wide'); st.title('Crypto AI Research Lab V5 — Advanced Intelligence'); st.caption('Experimental paper research • Binance spot USDT direction, not Kalshi settlement • Eastern time')
config=json.loads((ROOT/'thresholds.json').read_text()); hist=pd.read_csv(ROOT/'historical.csv'); hist['accuracy %']=hist.accuracy*100

MODELS=json.loads('{"BTC": {"5": {"Weighted scores": {"cols": ["Momentum", "Reversal"], "coef": [-0.031045413330294466, 0.03933690561564527], "intercept": -0.004611643867928826}, "Market-aware": {"cols": ["Momentum", "Reversal", "volatility", "volume", "trend"], "coef": [-0.009138468841123452, 0.04159324757651863, 7.9934979016906835, -0.0019976044075051564, -47.07218204890351], "intercept": -0.0067773029114430745}}, "15": {"Weighted scores": {"cols": ["Momentum", "Reversal"], "coef": [-0.09376626158938632, -0.03658469635755887], "intercept": -0.012902559671842126}, "Market-aware": {"cols": ["Momentum", "Reversal", "volatility", "volume", "trend"], "coef": [-0.06411266822250962, -0.032280973369037846, 48.59399558042672, -0.0013019802671543803, -62.78322302404629], "intercept": -0.037485482989320584}}}, "ETH": {"5": {"Weighted scores": {"cols": ["Momentum", "Reversal", "Cross-crypto"], "coef": [-0.06475576773483883, 0.029886474251102906, 0.011486273198718326], "intercept": -0.00641105342854898}, "Market-aware": {"cols": ["Momentum", "Reversal", "Cross-crypto", "volatility", "volume", "trend"], "coef": [-0.06663373019572967, 0.02959634124258591, 0.011542704843532594, 5.983815165016516, -0.0028179507242650998, 2.795497438130012], "intercept": -0.00790751957564736}}, "15": {"Weighted scores": {"cols": ["Momentum", "Reversal", "Cross-crypto"], "coef": [-0.10256093044587976, -0.023924748049647816, 0.012154188926112927], "intercept": -0.00802703685965801}, "Market-aware": {"cols": ["Momentum", "Reversal", "Cross-crypto", "volatility", "volume", "trend"], "coef": [-0.08631226957100392, -0.02106805000564268, 0.011529874986851233, 23.37686324618297, 0.006631557913047721, -25.21669612166399], "intercept": -0.03061916461269576}}}, "SOL": {"5": {"Weighted scores": {"cols": ["Momentum", "Reversal", "Cross-crypto"], "coef": [-0.06074549318113687, -0.015470700462740582, 0.025630529983482964], "intercept": -0.07501342988411916}, "Market-aware": {"cols": ["Momentum", "Reversal", "Cross-crypto", "volatility", "volume", "trend"], "coef": [-0.048622847146937785, -0.013897828699540375, 0.026373540267006668, 39.22590918991815, -0.004147915943696456, -16.126389513594006], "intercept": -0.10326145152770402}}, "15": {"Weighted scores": {"cols": ["Momentum", "Reversal", "Cross-crypto"], "coef": [-0.07659782422345347, 0.00943833505540855, -0.00809216277784244], "intercept": -0.03406868305029368}, "Market-aware": {"cols": ["Momentum", "Reversal", "Cross-crypto", "volatility", "volume", "trend"], "coef": [-0.05876168037824676, 0.012125465323395515, -0.00800287716038362, 34.69767363967269, -0.008933713363625953, -25.217138309808274], "intercept": -0.05342198037515018}}}, "XRP": {"5": {"Weighted scores": {"cols": ["Momentum", "Reversal", "Cross-crypto"], "coef": [-0.0528800851356017, -0.029709221495579863, 0.00645834041794233], "intercept": -0.07414041039343998}, "Market-aware": {"cols": ["Momentum", "Reversal", "Cross-crypto", "volatility", "volume", "trend"], "coef": [-0.04102444431040467, -0.029194636055749863, 0.006875167653399845, 39.87077287379529, 0.0029167011949346854, -19.42041740414823], "intercept": -0.1058954994426607}}, "15": {"Weighted scores": {"cols": ["Momentum", "Reversal", "Cross-crypto"], "coef": [-0.09289991401534967, -0.07135461969948825, 0.0019320742984887335], "intercept": -0.0578202143755558}, "Market-aware": {"cols": ["Momentum", "Reversal", "Cross-crypto", "volatility", "volume", "trend"], "coef": [-0.06444755857531471, -0.07016300215798973, 0.003003005326642723, 33.62983595142163, -0.006420226025845005, -47.21621558209533], "intercept": -0.0748711641733443}}}, "DOGE": {"5": {"Weighted scores": {"cols": ["Momentum", "Reversal", "Cross-crypto"], "coef": [-0.06416200047734766, -0.019811993717517917, -0.00856739755065037], "intercept": -0.0873955291417146}, "Market-aware": {"cols": ["Momentum", "Reversal", "Cross-crypto", "volatility", "volume", "trend"], "coef": [-0.0473993964186192, -0.017890751008732494, -0.008078212320475687, 58.36575447357326, -0.00859744874351638, -23.658421535070985], "intercept": -0.12663906268247038}}, "15": {"Weighted scores": {"cols": ["Momentum", "Reversal", "Cross-crypto"], "coef": [-0.11522495707440922, -0.030980009942149354, -0.011949017267233672], "intercept": -0.06003479684523881}, "Market-aware": {"cols": ["Momentum", "Reversal", "Cross-crypto", "volatility", "volume", "trend"], "coef": [-0.11881148409328234, -0.030483080189483702, -0.012422648103075879, 47.52221275077882, -0.011435537263992953, 4.791982622253007], "intercept": -0.08736694556707007}}}, "ZEC": {"5": {"Weighted scores": {"cols": ["Momentum", "Reversal", "Cross-crypto"], "coef": [-0.054214964681892526, 0.009636565789432554, 0.017533068494323286], "intercept": -0.02175947885086707}, "Market-aware": {"cols": ["Momentum", "Reversal", "Cross-crypto", "volatility", "volume", "trend"], "coef": [-0.06273405145753996, 0.008206449883358977, 0.017735306866570457, -4.8771327747386835, 0.008105856977675291, 6.3452784453136735], "intercept": -0.022770143972682774}}, "15": {"Weighted scores": {"cols": ["Momentum", "Reversal", "Cross-crypto"], "coef": [-0.07417729224842556, -0.036990979602745555, 0.0198708191336186], "intercept": -0.023327275792541978}, "Market-aware": {"cols": ["Momentum", "Reversal", "Cross-crypto", "volatility", "volume", "trend"], "coef": [-0.07330106436953995, -0.03665007281772089, 0.019661325556808815, 5.047617941989201, 0.00716816959412495, -0.8770405541657013], "intercept": -0.037733856642775815}}}}')
ADVANCED_HISTORY='coin,horizon,bot,total,signals,correct,accuracy\nBTC,5,Consensus,21022,209,103,0.49282296650717705\nBTC,5,Inverse Momentum,21022,10628,5581,0.5251223184042153\nBTC,5,Weighted scores,21022,387,207,0.5348837209302325\nBTC,5,Market-aware,21022,458,255,0.5567685589519651\nBTC,15,Consensus,7007,75,37,0.49333333333333335\nBTC,15,Inverse Momentum,7007,3399,1820,0.5354516034127684\nBTC,15,Weighted scores,7007,1158,633,0.5466321243523317\nBTC,15,Market-aware,7007,1043,549,0.5263662511984659\nETH,5,Consensus,21022,6427,3393,0.5279290493231679\nETH,5,Inverse Momentum,21022,10519,5691,0.5410210096016732\nETH,5,Weighted scores,21022,2884,1627,0.5641470180305131\nETH,5,Market-aware,21022,2913,1643,0.5640233436319945\nETH,15,Consensus,7007,2085,1034,0.49592326139088727\nETH,15,Inverse Momentum,7007,3355,1800,0.5365126676602087\nETH,15,Weighted scores,7007,1437,766,0.5330549756437022\nETH,15,Market-aware,7007,1382,750,0.5426917510853835\nSOL,5,Consensus,21022,7019,3620,0.5157429833309588\nSOL,5,Inverse Momentum,21022,10734,5608,0.5224520216135644\nSOL,5,Weighted scores,21022,3075,1712,0.5567479674796748\nSOL,5,Market-aware,21022,3127,1759,0.5625199872081867\nSOL,15,Consensus,7007,2329,1137,0.48819235723486476\nSOL,15,Inverse Momentum,7007,3505,1853,0.5286733238231098\nSOL,15,Weighted scores,7007,939,517,0.5505857294994675\nSOL,15,Market-aware,7007,925,512,0.5535135135135135\nXRP,5,Consensus,21021,6895,3597,0.5216823785351704\nXRP,5,Inverse Momentum,21021,10504,5521,0.5256092916984006\nXRP,5,Weighted scores,21021,1213,687,0.5663643858202803\nXRP,5,Market-aware,21021,1273,729,0.572663000785546\nXRP,15,Consensus,7007,2248,1146,0.5097864768683275\nXRP,15,Inverse Momentum,7007,3364,1793,0.5329964328180737\nXRP,15,Weighted scores,7007,983,527,0.5361139369277721\nXRP,15,Market-aware,7007,1034,552,0.5338491295938105\nDOGE,5,Consensus,20984,6741,3462,0.5135736537605696\nDOGE,5,Inverse Momentum,20984,10641,5620,0.5281458509538577\nDOGE,5,Weighted scores,20984,2496,1384,0.5544871794871795\nDOGE,5,Market-aware,20984,2733,1534,0.5612879619465788\nDOGE,15,Consensus,6993,2129,1062,0.49882573978393613\nDOGE,15,Inverse Momentum,6993,3459,1837,0.5310783463428737\nDOGE,15,Weighted scores,6993,1886,1032,0.5471898197242842\nDOGE,15,Market-aware,6993,1937,1065,0.54981930820857\nZEC,5,Consensus,21006,7137,3857,0.5404231469805241\nZEC,5,Inverse Momentum,21006,10526,5561,0.5283108493254798\nZEC,5,Weighted scores,21006,2031,1140,0.5612998522895125\nZEC,5,Market-aware,21006,2092,1171,0.5597514340344169\nZEC,15,Consensus,7002,2310,1208,0.5229437229437229\nZEC,15,Inverse Momentum,7002,3423,1811,0.5290680689453695\nZEC,15,Weighted scores,7002,741,383,0.5168690958164642\nZEC,15,Market-aware,7002,771,397,0.5149156939040207\n'
BOTS=['Momentum','Reversal','Cross-crypto','Consensus','Inverse Momentum','Weighted scores','Market-aware']
BASE=BOTS[:3]
def advanced(d,b,coin,h,details=None):
 x=inputs(d,b); x['volatility']=d.c.pct_change().rolling(20).std(); x['volume']=d.v/d.v.rolling(60).mean().replace(0,np.nan); x['trend']=d.c.ewm(span=5).mean()/d.c.ewm(span=20).mean()-1
 x=x.tail(1); result={k:int(v[0]) for k,v in signals(x,config[coin][str(h)]).items() if np.isfinite(x[k].iloc[0])}
 if 'Momentum' in result: result['Inverse Momentum']=-result['Momentum']
 expected=2 if coin=='BTC' else 3
 votes=[v for k,v in result.items() if k in BASE]
 if len(votes)==expected: result['Consensus']=1 if votes.count(1)>=2 else -1 if votes.count(-1)>=2 else 0
 for name,m in MODELS[coin][str(h)].items():
  vals=x[m['cols']].to_numpy()[0]
  if not np.isfinite(vals).all(): continue
  prob=1/(1+np.exp(-np.clip(vals@np.array(m['coef'])+m['intercept'],-700,700)))
  if details is not None: details[name]=float(prob)
  result[name]=1 if prob>=.55 else -1 if prob<=.45 else 0
 return result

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
    details={}
    for bot,s in advanced(d.loc[:stamp],feeds['BTC'].loc[:stamp],coin,h,details).items():
     if bot=='Consensus': continue # derive from frozen base votes below
     rec=db.execute('select signal from predictions where coin=? and h=? and start=? and bot=?',(coin,h,start,bot)).fetchone()
     if rec is None and 0<=time.time()-start<60:
      db.execute('insert or ignore into predictions values(?,?,?,?,?,?,NULL)',(coin,h,start,bot,s,float(d.loc[stamp,'c'])));rec=(s,)
     rows.append({'Coin':coin,'Minutes':h,'Start ET':label,'Remaining':f'{remain//60}:{remain%60:02d}','Bot':bot,'Pup':details.get(bot),'Signal':{1:'UP',-1:'DOWN',0:'NO TRADE'}[rec[0] if rec else s],'Status':'Recorded' if rec else 'Recovered — not scored'})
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
   cols=st.columns(8)
   for col,name in zip(cols,['Coin','Momentum','Reversal','Cross-Crypto','Consensus','Inverse','Weighted','Market AI']): col.markdown(f'**{name}**')
   for coin in COINS:
    cols=st.columns(8); cols[0].markdown(f'**{coin}**')
    for col,bot in zip(cols[1:],BOTS):
     if bot=='Consensus':
      votes=part[(part.Coin==coin)&part.Bot.isin(BASE)]; expected=2 if coin=='BTC' else 3
      if len(votes)!=expected: col.caption('Waiting'); continue
      up=int((votes.Signal=='UP').sum()); down=int((votes.Signal=='DOWN').sum()); signal='UP' if up>=2 else 'DOWN' if down>=2 else 'NO TRADE'
      status='Recorded' if (votes.Status=='Recorded').all() else 'Recovered'
      col.caption(f'{max(up,down)}/{expected} agree')
     else:
      match=part[(part.Coin==coin)&(part.Bot==bot)]
      if match.empty: col.caption('N/A' if coin=='BTC' and bot=='Cross-crypto' else 'Waiting'); continue
      r=match.iloc[0]; signal=r.Signal; status=r.Status
     color={'UP':'#15803d','DOWN':'#b91c1c','NO TRADE':'#64748b'}[signal]; col.markdown(f'<span style="background:{color};color:white;padding:4px 8px;border-radius:5px;font-weight:600">{signal}</span>',unsafe_allow_html=True)
     if bot in ('Weighted scores','Market-aware') and pd.notna(r.Pup): col.caption(f'UP {r.Pup:.1%} · DOWN {1-r.Pup:.1%} (recomputed)')
     if status!='Recorded': col.caption('Recovered • not scored')
   st.divider()
  st.caption('Model probabilities are recomputed from interval-start candles; recorded directions remain frozen. Threshold: 55%.')
 else:
  st.info('Waiting for live market data and interval signals.')
 st.subheader('Consensus forward accuracy')
 consensus=[]
 for (coin,h,start),g in history[history.bot.isin(BASE)].groupby(['coin','h','start']):
  expected=2 if coin=='BTC' else 3
  if len(g)!=expected or g.actual.isna().any() or g.actual.nunique()!=1: continue
  up=int((g.signal==1).sum()); down=int((g.signal==-1).sum()); votes=max(up,down)
  if votes<2: continue
  consensus.append(dict(coin=coin,h=h,agreement=f'{votes}/{expected}',correct=int((up>down)==bool(g.actual.iloc[0]))))
 if consensus:
  cs=pd.DataFrame(consensus).groupby(['coin','h','agreement']).correct.agg(['size','sum','mean']).reset_index(); cs.columns=['Coin','Minutes','Agreement','Signals','Correct','Accuracy']; cs.Accuracy*=100; st.dataframe(cs,hide_index=True)
 else: st.info('Waiting for settled intervals with at least two agreeing recorded bots.')
 st.caption('Consensus uses existing recorded votes, including prior history. Agreement is not a probability.')
 st.subheader('Forward accuracy leaderboard'); settled=history[history.actual.notna()].copy(); settled['active']=settled.signal!=0; settled['correct']=settled.active & ((settled.signal>0)==settled.actual); summary=settled.groupby(['coin','h','bot']).agg(total=('signal','size'),signals=('active','sum'),correct=('correct','sum')).reset_index(); summary['accuracy %']=100*summary.correct/summary.signals.replace(0,np.nan); 
 if consensus:
  cc=pd.DataFrame(consensus).groupby(['coin','h']).correct.agg(['size','sum']).reset_index(); cc['bot']='Consensus'; cc['signals']=cc['size']; cc['correct']=cc['sum']; cc['total']=np.nan; cc['accuracy %']=100*cc.correct/cc.signals; summary=pd.concat([summary,cc[summary.columns]],ignore_index=True)
 st.dataframe(summary,hide_index=True); st.download_button('Export forward history',history.to_csv(index=False),'research_history.csv'); st.caption('Keep app open to capture new intervals. Cloud storage may reset; export regularly. Missing settlements are not scored.')
panel()
with st.expander("Historical holdout results"):
 st.dataframe(hist.drop(columns="accuracy"),hide_index=True)

with st.expander("Advanced historical results — 55% model threshold"):
 import io
 adv=pd.read_csv(io.StringIO(ADVANCED_HISTORY)); adv["accuracy %"]=100*adv.correct/adv.signals.replace(0,np.nan); st.dataframe(adv,hide_index=True)
