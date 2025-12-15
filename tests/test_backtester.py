import sys
import os
import pandas as pd

# Ensure src is in the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from backtester import Backtester

def print_result(test_name, success, message):
    if success:
        print(f"{test_name}: PASS ({message})")
    else:
        print(f"{test_name}: FAIL ({message})")

def run_backtest_suite():
    print("\n--- 💰 Running Backtester Stress Tests ---")

    # TEST 1: The "Perfect" Trade (10% Profit)
    # Scenario: Buy $100 -> Sell $110. One single trade.
    dates = pd.date_range(start='2023-01-01', periods=5)
    df_1 = pd.DataFrame({
        'date': dates,
        'close': [100, 100, 105, 110, 110],
        'entry_signal': [False, True, False, False, False], # Buy Day 1 ($100)
        'exit_signal':  [False, False, False, True, False]  # Sell Day 3 ($110)
    })

    bt_1 = Backtester(initial_capital=1000)
    res_1 = bt_1.run_backtest(df_1)
    success_1 = (res_1['final_capital'] == 1100.0) and (res_1['total_trades'] == 1)
    print_result("Test 1 (Single Win)", success_1, f"Profit: {res_1['total_return_pct']}% (Expected 10.0%)")

    # TEST 2: The "Double" Trade (Compounding)
    # Scenario: 
    # Trade A: Buy $100 -> Sell $110 (+10%). Cap goes $1000 -> $1100.
    # Trade B: Buy $110 -> Sell $121 (+10%). Cap goes $1100 -> $1210.
    dates = pd.date_range(start='2023-01-01', periods=10)
    df_2 = pd.DataFrame({
        'date': dates,
        'close': [100, 100, 110, 110, 110, 110, 121, 121, 121, 121],
        'entry_signal': [False, True, False, False, False, True, False, False, False, False], 
                        # Buy Day 1 ($100) ... Buy Day 5 ($110)
        'exit_signal':  [False, False, True, False, False, False, True, False, False, False]
                        # Sell Day 2 ($110) ... Sell Day 6 ($121)
    })

    bt_2 = Backtester(initial_capital=1000)
    res_2 = bt_2.run_backtest(df_2)
    
    # Calculation:
    # T1: $1000 -> 10 shares @ 100. Sell @ 110 -> $1100.
    # T2: $1100 -> 10 shares @ 110. Sell @ 121 -> $1210.
    # Final Cap: $1210.
    success_2 = res_2['final_capital'] == 1210.0
    print_result("Test 2 (Compounding)", success_2, f"Final Capital: ${res_2['final_capital']} (Expected $1210.0)")

    # TEST 3: The "Losing" Streak
    # Scenario: Buy $100 -> Sell $90 (-10%).
    df_3 = pd.DataFrame({
        'date': dates[:5],
        'close': [100, 100, 95, 90, 90],
        'entry_signal': [False, True, False, False, False], # Buy @ 100
        'exit_signal':  [False, False, False, True, False]  # Sell @ 90
    })

    bt_3 = Backtester(initial_capital=1000)
    res_3 = bt_3.run_backtest(df_3)
    
    # Math: $1000 -> 10 shares. Sell @ 90 -> $900. Loss $100.
    success_3 = res_3['final_capital'] == 900.0
    print_result("Test 3 (Loss)", success_3, f"Final Capital: ${res_3['final_capital']} (Expected $900.0)")

    # TEST 4: Max Drawdown Calculation
    # Scenario: Account goes $1000 -> $1500 -> $750.
    # Peak was $1500. Drop to $750 is a 50% Drawdown.
    # Note: We simulate this by checking the internal logic of the backtester
    # manually via a fake equity curve since forcing exact prices is tricky.
    bt_4 = Backtester(initial_capital=1000)
    bt_4.equity_curve = [1000, 1200, 1500, 1000, 750, 800]     
    report = bt_4.generate_report()
    success_4 = report['max_drawdown_pct'] == -50.0
    print_result("Test 4 (Drawdown Math)", success_4, f"Max DD: {report['max_drawdown_pct']}% (Expected -50.0%)")

    # TEST 5: Ignore Duplicate Signals
    # Scenario: Entry signal stays True for 3 days. We should only buy ONCE.
    df_5 = pd.DataFrame({
        'date': dates[:5],
        'close': [100, 100, 100, 110, 110],
        'entry_signal': [False, True, True, True, False], # Signal is TRUE 3 days in a row
        'exit_signal':  [False, False, False, False, True] # Exit later
    })

    bt_5 = Backtester(initial_capital=1000)
    res_5 = bt_5.run_backtest(df_5)
    success_5 = res_5['total_trades'] == 1
    print_result("Test 5 (Duplicate Signals)", success_5, f"Total Trades: {res_5['total_trades']} (Expected 1)")

if __name__ == "__main__":
    run_backtest_suite()