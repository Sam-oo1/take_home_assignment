import sys
import os
import pandas as pd
import numpy as np

# Ensure src is in the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from strategy_executor import StrategyExecutor
from ast_parser import parse_dsl

def print_result(test_name, success, message):
    if success:
        print(f"{test_name}: PASS ({message})")
    else:
        print(f"{test_name}: FAIL ({message})")

def run_suite():
    print("\n--- 🏎️  Running 8-Point Executor Stress Test ---")


    # TEST 1: The "Golden Cross" (CROSSED_ABOVE + AND Logic)
    # Scenario: Price crosses SMA(5) upwards AND Volume is high.
    # Data: Price 99 (Below SMA) -> 110 (Above SMA). Volume 50k.
    dates = pd.date_range(start='2023-01-01', periods=10)
    df_1 = pd.DataFrame({
        'date': dates,
        'close': [100.0]*4 + [99.0, 110.0] + [100.0]*4, # Cross happens at index 5
        'volume': [1000]*5 + [50000] + [1000]*4         # Volume spike at index 5
    })
    
    rule_1 = "ENTRY: CLOSE CROSSED_ABOVE SMA(CLOSE, 5) AND VOLUME > 10000"
    ast_1 = parse_dsl(rule_1)
    res_1 = StrategyExecutor(df_1).generate_signals(ast_1)
    
    # Check Index 5 (Jan 06)
    success_1 = res_1.at[5, 'entry_signal'] == True
    print_result("Test 1 (Golden Cross)", success_1, "Signal found at cross point with volume filter")

    # TEST 2: Indicator Threshold (RSI Exit)
    # Scenario: Price crashes to trigger RSI < 30.
    # Data: Price drops from 100 to 10 linearly.
    df_2 = pd.DataFrame({
        'date': pd.date_range(start='2023-01-01', periods=20),
        'close': np.linspace(100, 10, 20),
        'volume': [1000] * 20
    })
    
    rule_2 = "ENTRY: CLOSE > 0\nEXIT: RSI(CLOSE, 14) < 30"
    ast_2 = parse_dsl(rule_2)
    res_2 = StrategyExecutor(df_2).generate_signals(ast_2)
    
    # RSI should be oversold in the last few rows
    success_2 = res_2['exit_signal'].sum() > 0
    print_result("Test 2 (RSI Indicator)", success_2, f"Found {res_2['exit_signal'].sum()} exit signals during crash")

    # TEST 3: Lookback Logic (Breakout) 
    # Scenario: Close > Yesterday's High.
    # Data: Day 0 High=105. Day 1 Close=106.
    df_3 = pd.DataFrame({
        'date': dates,
        'close': [100, 106, 100, 100, 100, 100, 100, 100, 100, 100],
        'high':  [105, 108, 100, 100, 100, 100, 100, 100, 100, 100],
        'volume': [1000] * 10
    })
    
    rule_3 = "ENTRY: CLOSE > HIGH[1]"
    ast_3 = parse_dsl(rule_3)
    res_3 = StrategyExecutor(df_3).generate_signals(ast_3)
    success_3 = res_3.at[1, 'entry_signal'] == True
    print_result("Test 3 (Lookback)", success_3, "Identified breakout above yesterday's high")

    # TEST 4: "Crossed Below" (Stop Loss) 
    # Scenario: Price crosses SMA(5) downwards.
    # Data: Price 110 (Above SMA) -> 90 (Below SMA).
    df_4 = pd.DataFrame({
        'date': dates,
        'close': [100.0]*4 + [110.0, 90.0] + [100.0]*4, 
        'volume': [1000] * 10
    })
    
    rule_4 = "ENTRY: CLOSE > 0\nEXIT: CLOSE CROSSED_BELOW SMA(CLOSE, 5)"
    ast_4 = parse_dsl(rule_4)
    res_4 = StrategyExecutor(df_4).generate_signals(ast_4)
    
    # Check Index 5 for Exit
    success_4 = res_4.at[5, 'exit_signal'] == True
    print_result("Test 4 (Cross Below)", success_4, "Signal fired when price dropped below SMA")

    # TEST 5: Nested Boolean Logic 
    # Scenario: (A AND B) OR C
    # Data: Fails (A and B), but Passes C (Volume).
    df_5 = pd.DataFrame({
        'date': dates,
        'close': [100] * 10, # Fails price checks
        'volume': [1000, 5000000, 1000, 1000, 1000, 1000, 1000, 1000, 1000, 1000] # Index 1 fits C
    })
    
    # Rule: (Close > 200 AND RSI < 30) OR Volume > 1000000
    # Left side is False. Right side (Volume) is True at Index 1.
    rule_5 = "ENTRY: (CLOSE > 200 AND RSI(CLOSE, 14) < 30) OR VOLUME > 1000000"
    ast_5 = parse_dsl(rule_5)
    res_5 = StrategyExecutor(df_5).generate_signals(ast_5)
    
    success_5 = res_5.at[1, 'entry_signal'] == True
    print_result("Test 5 (Nested Logic)", success_5, "OR condition triggered despite complex AND failing")

    # TEST 6: Scalar Cross (The "Fix" Verification)
    # Scenario: Price crosses above fixed number 50.
    # Data: 49 -> 51.
    # Note: This verifies the scalar fix we just added.
    df_6 = pd.DataFrame({
        'date': dates,
        'close': [40, 49, 51, 55, 60, 60, 60, 60, 60, 60],
        'volume': [1000] * 10
    })
    
    rule_6 = "ENTRY: CLOSE CROSSED_ABOVE 50"
    ast_6 = parse_dsl(rule_6)
    res_6 = StrategyExecutor(df_6).generate_signals(ast_6)
    
    # Index 2: 51 > 50 (Current) AND 49 < 50 (Previous) -> True
    success_6 = res_6.at[2, 'entry_signal'] == True
    print_result("Test 6 (Scalar Cross)", success_6, "Detected crossing above fixed number 50")

    # TEST 7: Simple Price Threshold 
    # Scenario: Buy if Close > 150.
    df_7 = pd.DataFrame({
        'date': dates,
        'close': [100, 140, 160, 140, 100, 100, 100, 100, 100, 100],
        'volume': [1000] * 10
    })
    
    rule_7 = "ENTRY: CLOSE > 150"
    ast_7 = parse_dsl(rule_7)
    res_7 = StrategyExecutor(df_7).generate_signals(ast_7)
    
    success_7 = res_7.at[2, 'entry_signal'] == True
    print_result("Test 7 (Simple Price)", success_7, "Correctly flagged Close > 150")

    # TEST 8: Simple Volume Threshold 
    # Scenario: Buy if Volume > 2000.
    df_8 = pd.DataFrame({
        'date': dates,
        'close': [100] * 10,
        'volume': [1000, 1000, 5000, 1000, 1000, 1000, 1000, 1000, 1000, 1000]
    })
    
    rule_8 = "ENTRY: VOLUME > 2000"
    ast_8 = parse_dsl(rule_8)
    res_8 = StrategyExecutor(df_8).generate_signals(ast_8)
    
    success_8 = res_8.at[2, 'entry_signal'] == True
    print_result("Test 8 (Simple Volume)", success_8, "Correctly flagged Volume > 2000")

if __name__ == "__main__":
    run_suite()