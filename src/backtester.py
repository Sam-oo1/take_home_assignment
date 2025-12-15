import pandas as pd

class Backtester:
    def __init__(self, initial_capital=10000):
        self.initial_capital = initial_capital
        self.capital = initial_capital
        self.position = None  # Stores current trade: {'price': 100, 'size': 10, ...}
        self.trades = []      # List of all completed trades
        self.equity_curve = [] # Tracks account value over time

    def run_backtest(self, df):
        """
        Simulator Loop
        Iterates through the DataFrame row-by-row to execute trades based on signals.
        """
        # Validation: Ensure signals exist
        if 'entry_signal' not in df.columns or 'exit_signal' not in df.columns:
            raise ValueError("DataFrame must contain 'entry_signal' and 'exit_signal' columns.")

        # Loop through every day in the data
        for index, row in df.iterrows():
            date = row.get('date', index)
            price = row['close']
            
            #  LOGIC: Check Signals
            
            if self.position:
                # Check for EXIT signal
                if row['exit_signal']:
                    self._close_position(price, date)
            
            elif not self.position:
                # Check for ENTRY signal
                if row['entry_signal']:
                    self._open_position(price, date)
            
            # TRACKING: Calculate Daily Account Value
            current_equity = self.capital
            if self.position:
                # Mark-to-Market value: Cash + (Current Price * Shares Held)
                current_equity = self.capital - (self.position['entry_price'] * self.position['size']) + (price * self.position['size'])
            
            self.equity_curve.append(current_equity)

        return self.generate_report()

    def _open_position(self, price, date):
        """
        Executes a BUY trade.
        """
        # Strategy: Invest ~100% of available capital
        size = int(self.capital // price)
        
        if size > 0:
            self.position = {
                'entry_date': date,
                'entry_price': price,
                'size': size
            }
            

    def _close_position(self, price, date):
        """
        Executes a SELL trade and records Profit/Loss.
        """
        pos = self.position
        
        # Calculate Math
        revenue = pos['size'] * price
        cost = pos['size'] * pos['entry_price']
        pnl = revenue - cost
        return_pct = (pnl / cost) * 100 if cost > 0 else 0

        # Update Account Balance
        self.capital += pnl
        
        # Record Trade (Assignment Requirement)
        self.trades.append({
            'entry_date': pos['entry_date'],
            'exit_date': date,
            'entry_price': pos['entry_price'],
            'exit_price': price,
            'pnl': round(pnl, 2),
            'return_pct': round(return_pct, 2)
        })
        self.position = None

    def generate_report(self):
        """
        Calculates final statistics (Part 5 & 6 Requirement).
        """
        total_return = ((self.capital - self.initial_capital) / self.initial_capital) * 100
        
        # Max Drawdown Calculation
        equity_series = pd.Series(self.equity_curve)
        rolling_max = equity_series.cummax()
        drawdown = (equity_series - rolling_max) / rolling_max
        max_drawdown = drawdown.min() * 100 if not drawdown.empty else 0.0

        return {
            'initial_capital': self.initial_capital,
            'final_capital': round(self.capital, 2),
            'total_return_pct': round(total_return, 2),
            'max_drawdown_pct': round(max_drawdown, 2),
            'total_trades': len(self.trades),
            'trades': self.trades
        }