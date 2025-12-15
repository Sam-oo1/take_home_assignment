import sys
import os
import json
import pandas as pd

sys.path.append(os.path.dirname(__file__))

from nl_parser import parse_natural_language   
from json_to_dsl import generate_dsl           
from ast_parser import parse_dsl              
from strategy_executor import StrategyExecutor 
from backtester import Backtester              

def load_data(filepath):
    """Utility to load and clean CSV data."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Data file not found: {filepath}")
    
    df = pd.read_csv(filepath)
    df.columns = [c.lower() for c in df.columns] # Standardize cols
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'])
    return df

def run_pipeline(data_path, user_input, use_nlp=False):
    print("\n" + "="*100)
    print("STARTING ALGORITHMIC TRADING PIPELINE")
    print("="*100)
    
    # Natural Language Processing 
    if use_nlp:
        print(f"\nUser Input: '{user_input}'")
        
        # Get the Structure 
        print("Step 1: Translating Natural Language to Structure...")
        rules_object = parse_natural_language(user_input)
        
        if not rules_object:
            print("Error: NLP failed to return a valid strategy structure.")
            return

        # Convert to DSL String (Part 6 Requirement)
        print("Step 2: Generating DSL Text...")
        dsl_strategy = generate_dsl(rules_object)
        print(f" Generated DSL:\n{dsl_strategy}")
        
    else:
        # Direct DSL Mode
        print("\n Using Raw DSL Input.")
        dsl_strategy = user_input

    # Parsing 
    print("\nParsing Strategy into AST...")
    # Now 'dsl_strategy' is guaranteed to be a string
    ast = parse_dsl(dsl_strategy)
    if not ast:
        print(" Critical Error: Parsing failed.")
        return

    # Execution 
    print("\n⚡ Applying Logic to Market Data...")
    try:
        df = load_data(data_path)
        executor = StrategyExecutor(df)
        df_signals = executor.generate_signals(ast)
        
        n_entries = df_signals['entry_signal'].sum()
        n_exits = df_signals['exit_signal'].sum()
        print(f"Signals Generated: {n_entries} Buys / {n_exits} Sells")
    except Exception as e:
        print(f"Execution Error: {e}")
        return

    # Backtesting 
    print("\nSimulating Trades (Backtest)...")
    backtester = Backtester(initial_capital=10000)
    results = backtester.run_backtest(df_signals)

    # Reporting 
    print("\n" + "="*60)
    print("FINAL PERFORMANCE REPORT")
    print("="*60)
    print(json.dumps(results, indent=4, default=str))

if __name__ == "__main__":
    # DEMO DATA GENERATION
    csv_file = "demo_data.csv"
    if not os.path.exists(csv_file):
        print("ℹGenerating dummy CSV data...")
        dates = pd.date_range(start='2023-01-01', periods=100)
        import numpy as np
        # Create a trend: Price goes 100 -> 200
        df_demo = pd.DataFrame({
            'date': dates,
            'close': np.linspace(100, 200, 100),
            'volume': [1000] * 100
        })
        df_demo.to_csv(csv_file, index=False)

    # CONFIGURATION 
    # Toggle this to TRUE to demonstrate Part 1 (Natural Language)
    USE_NATURAL_LANGUAGE_MODE = True

    if USE_NATURAL_LANGUAGE_MODE:
        # Scenario: Non-technical user
        strategy = "Buy when Close > 105. Sell when Close > 195."
    else:
        # Scenario: Power user
        strategy = """
        ENTRY: CLOSE > 105
        EXIT: CLOSE > 195
        """

    # RUN 
    run_pipeline(csv_file, strategy, use_nlp=USE_NATURAL_LANGUAGE_MODE)