import unittest
import pandas as pd
from indiaalgokit.backtest import backtest, ema_signals


class BacktestTests(unittest.TestCase):
    def setUp(self):
        self.bars = pd.DataFrame({
            "timestamp": pd.date_range("2026-01-01", periods=4, freq="5min"),
            "open": [100, 110, 120, 130],
            "close": [105, 115, 125, 135],
        })

    def test_next_open_and_exit(self):
        result = backtest(self.bars, pd.Series([1, 0, 0, 0]), starting_cash=1000,
                          allocation=1, fee_bps=0, slippage_bps=0)
        trade = result.trades.iloc[0]
        self.assertEqual(trade.entry_price, 110)
        self.assertEqual(trade.exit_price, 120)
        self.assertEqual(trade.quantity, 9)
        self.assertEqual(result.ending_cash, 1090)

    def test_no_same_bar_entry(self):
        r = backtest(self.bars, pd.Series([0, 0, 0, 1]))
        self.assertTrue(r.trades.empty)
        self.assertEqual(r.ending_cash, r.starting_cash)

    def test_costs(self):
        s = pd.Series([1, 1, 0, 0])
        a = backtest(self.bars, s, fee_bps=0, slippage_bps=0)
        b = backtest(self.bars, s, fee_bps=10, slippage_bps=5)
        self.assertLess(b.ending_cash, a.ending_cash)

    def test_invalid_signal(self):
        with self.assertRaises(ValueError):
            backtest(self.bars, pd.Series([0, 2, 1, 0]))

    def test_out_of_order(self):
        with self.assertRaises(ValueError):
            backtest(self.bars.iloc[::-1], pd.Series([0, 1, 0, 1], index=[3, 2, 1, 0]))

    def test_ema_warmup(self):
        s = ema_signals(self.bars, 2, 3)
        self.assertEqual(s.iloc[:2].tolist(), [0, 0])
        self.assertEqual(s.iloc[-1], 1)


if __name__ == "__main__":
    unittest.main()
