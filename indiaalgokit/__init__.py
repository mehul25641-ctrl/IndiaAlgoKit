"""Educational paper-trading indicators."""
import pandas as pd

def indicators(df):
    d = df.copy()
    c = d['close']
    for n in (9,21,44):
        d[f'ema{n}'] = c.ewm(span=n, adjust=False).mean()
    delta = c.diff()
    gain = delta.clip(lower=0).ewm(alpha=1/14, adjust=False, min_periods=14).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1/14, adjust=False, min_periods=14).mean()
    d['rsi'] = (100-100/(1+gain/loss)).mask((gain==0)&(loss==0),50)
    typical = (d.high+d.low+c)/3
    day = pd.to_datetime(d['timestamp']).dt.date
    d['vwap'] = (typical*d.volume).groupby(day).cumsum()/d.volume.groupby(day).cumsum().replace(0,float('nan'))
    return d

def nr4(df):
    r = df.high-df.low
    return r.eq(r.rolling(4).min()) & r.rolling(4).count().eq(4)

def risk_quantity(entry, stop, risk):
    if entry == stop or risk <= 0: raise ValueError('Invalid risk or stop')
    return int(risk/abs(entry-stop))
