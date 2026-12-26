"""Offline, long-only educational paper-trading backtest.

Signals are generated at completed candle close and executed at the next
candle's open. No live market data or broker orders are used.
"""
from dataclasses import dataclass
import math

import pandas as pd


@dataclass(frozen=True)
class BacktestResult:
    trades: pd.DataFrame
    starting_cash: float
    ending_cash: float
    max_drawdown_pct: float

    @property
    def return_pct(self) -> float:
        return (self.ending_cash / self.starting_cash - 1) * 100

    @property
    def win_rate(self) -> float:
        return float((self.trades["pnl"] > 0).mean() * 100) if len(self.trades) else 0.0


def ema_signals(bars: pd.DataFrame, fast: int = 9, slow: int = 21) -> pd.Series:
    """Target long/flat position after each completed candle."""
    if not isinstance(fast, int) or not isinstance(slow, int) or not 0 < fast < slow:
        raise ValueError("Choose integer periods with 0 < fast < slow")
    close = bars["close"]
    a = close.ewm(span=fast, adjust=False, min_periods=fast).mean()
    b = close.ewm(span=slow, adjust=False, min_periods=slow).mean()
    return (a > b).astype(int)


def backtest(bars: pd.DataFrame, signals: pd.Series, *, starting_cash: float = 50000,
             fee_bps: float = 10, slippage_bps: float = 5,
             allocation: float = 0.5) -> BacktestResult:
    """Simulate one cash equity instrument, without leverage or short sales.

    Each entry uses at most allocation of available cash including entry fee.
    Exit fees are charged separately; any open position is closed at the
    final candle close with slippage and fees. Signals must be 0 or 1 and
    aligned with bars. Drawdown is sampled at candle closes.
    """
    vals = (starting_cash, fee_bps, slippage_bps, allocation)
    if not all(math.isfinite(v) for v in vals) or not (
        starting_cash > 0 and 0 <= fee_bps < 10000 and
        0 <= slippage_bps < 10000 and 0 < allocation <= 1
    ):
        raise ValueError("Invalid cash, costs or allocation")
    if bars.empty or not {"timestamp", "open", "close"}.issubset(bars.columns):
        raise ValueError("Nonempty bars with timestamp, open and close required")
    if not bars.index.equals(signals.index) or not signals.isin([0, 1]).all():
        raise ValueError("Signals must be aligned and contain only 0 or 1")
    times = pd.to_datetime(bars.timestamp, errors="raise")
    if times.isna().any() or times.duplicated().any() or not times.is_monotonic_increasing:
        raise ValueError("Sort candles by unique, increasing timestamp")
    prices = bars[["open", "close"]].apply(pd.to_numeric, errors="raise")
    if not prices.apply(lambda col: col.map(lambda x: math.isfinite(x) and x > 0)).all().all():
        raise ValueError("Prices must be positive and finite")
    f, s = fee_bps / 10000, slippage_bps / 10000
    cash, qty = float(starting_cash), 0
    entry_cost, entry_price, entry_time = 0.0, 0.0, None
    trades, equity = [], [cash]

    def exit_position(price, timestamp):
        nonlocal cash, qty
        px = price * (1 - s)
        proceeds = qty * px * (1 - f)
        cash += proceeds
        trades.append(dict(entry_time=entry_time, exit_time=timestamp,
                           quantity=qty, entry_price=entry_price,
                           exit_price=px, pnl=proceeds-entry_cost))
        qty = 0

    for i in range(len(bars)):
        op, close = prices.iloc[i]
        if i:
            target = signals.iloc[i-1]
            if target == 0 and qty:
                exit_position(op, times.iloc[i])
            elif target == 1 and not qty:
                entry_price = op * (1+s)
                qty = int(cash * allocation / (entry_price * (1+f)))
                if qty:
                    entry_cost = qty * entry_price * (1+f)
                    entry_time = times.iloc[i]
                    cash -= entry_cost
        equity.append(cash + qty * close * (1-s) * (1-f))
    if qty:
        exit_position(prices.close.iloc[-1], times.iloc[-1])
    equity.append(cash)
    curve = pd.Series(equity)
    drawdown = (1-curve/curve.cummax()).max()*100
    columns = ["entry_time", "exit_time", "quantity", "entry_price", "exit_price", "pnl"]
    return BacktestResult(pd.DataFrame(trades, columns=columns), starting_cash, cash, float(drawdown))
