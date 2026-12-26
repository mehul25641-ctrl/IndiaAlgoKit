# IndiaAlgoKit
An early-stage educational paper-trading toolkit. No live orders or market data are provided.

## Install
`pip install -e .`

## Usage
```python
import pandas as pd
from indiaalgokit import indicators, nr4, risk_quantity
bars = pd.read_csv('bars.csv')
print(indicators(bars).tail())
print(risk_quantity(100, 95, 1500))
```
CSV columns: timestamp (exchange-local time), high, low, close, volume. Use sorted, completed candles for one instrument. NR4 detects the narrowest range in four bars, not an entry signal. Risk quantity excludes fees, slippage and lot-size rules. No profitability claims.

## Offline backtesting
Simulate a long-only cash-equity strategy with completed-candle EMA signals, next-open fills, fees, slippage, trade history and drawdown. See [BACKTEST.md](BACKTEST.md) for usage and limitations (English and Gujarati).

## Tests
`python -m unittest discover -s tests`

## Roadmap
Opening range breakout, gap fade, broker adapters and expanded Gujarati documentation are planned. No live trading integration is provided.

## Contributing
Open an issue describing a reproducible problem or submit a tested pull request. Do not upload API keys or private market data.

MIT license (see repository LICENSE).
