# Offline backtesting and paper trading

Run an educational long-only cash-equity simulation on historical CSV candles.
The CSV must contain timestamp, open and close columns, sorted ascending and
without duplicate timestamps. Prices must be positive. Use a single instrument
and completed exchange-local candles.

```python
import pandas as pd
from indiaalgokit.backtest import backtest, ema_signals

bars = pd.read_csv("bars.csv")
signals = ema_signals(bars, fast=9, slow=21)
result = backtest(bars, signals, starting_cash=50000,
                  fee_bps=10, slippage_bps=5, allocation=0.5)
print(result.trades)
print(result.return_pct, result.win_rate, result.max_drawdown_pct)
```

Signals use completed candle closes, with next-open execution. The final open
position is liquidated at the final close. Fee and slippage rates are illustrative,
not an actual Indian broker tariff. No shorting, exchange fees breakdown, corporate
actions, market impact, or live execution. No claims about future returns.
Test on independently sourced historical data before drawing conclusions.

## ગુજરાતી
આ મોડ્યુલ CSVમાં રહેલા ઐતિહાસિક ભાવ પરથી પેપર ટ્રેડિંગનું સિમ્યુલેશન કરે છે.
કોઈ ખરેખર ઓર્ડર મૂકાતો નથી. ફી અને સ્લિપેજ માત્ર અનુમાનિત છે.
ફક્ત પૂર્ણ થયેલી કેન્ડલ પછી જ સિગ્નલ અમલમાં આવે છે. કોઈ નફાની ગેરંટી નથી.

## Tests
`python -m unittest discover -s tests`
