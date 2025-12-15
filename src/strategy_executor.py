import pandas as pd

class StrategyExecutor:
    def __init__(self, df: pd.DataFrame):
        """
        evaluates ... over a pandas DataFrame containing OHLCV data
        """
        # Standardize column names
        self.df = df.copy()
        self.df.columns = [c.lower() for c in self.df.columns]
        
        # Validation
        required_cols = ['close'] 
        for col in required_cols:
            if col not in self.df.columns:
                print(f"Warning: '{col}' column missing from DataFrame.")

    def generate_signals(self, ast):
        """
        Return a list or DataFrame of entry/exit boolean values
        """
        # Evaluate Entry Logic
        if 'entry' in ast and ast['entry']:
            self.df['entry_signal'] = self._evaluate_node(ast['entry'])
        else:
            self.df['entry_signal'] = False

        # Evaluate Exit Logic
        if 'exit' in ast and ast['exit']:
            self.df['exit_signal'] = self._evaluate_node(ast['exit'])
        else:
            self.df['exit_signal'] = False
            
        return self.df

    def _evaluate_node(self, node):
        """
        Recursive interpreter that executes the logic defined in the AST.
        """
        if isinstance(node, (int, float)):
            return node

        node_type = node['type']

        # BOOLEAN LOGIC (AND / OR) 
        if node_type == 'logic':
            left_res = self._evaluate_node(node['left'])
            right_res = self._evaluate_node(node['right'])
            
            if node['operator'] == 'AND':
                return left_res & right_res
            elif node['operator'] == 'OR':
                return left_res | right_res

        # COMPARISONS (> < ==) 
        elif node_type == 'comparison':
            left_val = self._evaluate_node(node['left'])
            right_val = self._evaluate_node(node['right'])
            op = node['operator']

            if op == '>': return left_val > right_val
            elif op == '<': return left_val < right_val
            elif op == '>=': return left_val >= right_val
            elif op == '<=': return left_val <= right_val
            elif op == '==': return left_val == right_val
            
            # CROSS LOGIC 
            elif op in ['CROSSED_ABOVE', 'CROSSED_BELOW']:
                def get_prev(val):
                    if isinstance(val, pd.Series):
                        return val.shift(1)
                    return val 

                prev_left = get_prev(left_val)
                prev_right = get_prev(right_val)

                if op == 'CROSSED_ABOVE':
                    return (left_val > right_val) & (prev_left < prev_right)
                elif op == 'CROSSED_BELOW':
                    return (left_val < right_val) & (prev_left > prev_right)

        # INDICATORS 
        elif node_type == 'function':
            return self._calculate_indicator(node['name'], node['params'])
        
        # VARIABLES 
        elif node_type == 'variable':
            col_name = node['name'].lower()
            series = self.df[col_name]
            if node.get('lookback', 0) > 0:
                series = series.shift(node['lookback'])
            return series
            
        # NUMBERS (Wrapped in Dict)
        elif node_type == 'number':
            return float(node.get('value', node))

        raise ValueError(f"Unknown Node Type: {node_type}")

    def _calculate_indicator(self, name, params):
        """
        Calculates indicators (SMA, RSI) using Pandas rolling windows.
        """
        name = name.upper()
        
        # Recursively resolve arguments
        args = []
        for p in params:
            if isinstance(p, dict): 
                args.append(self._evaluate_node(p))
            else: 
                args.append(p)

        # Simple Moving Average (SMA)
        if name == 'SMA':
            series = args[0]
            period = int(args[1])
            return series.rolling(window=period).mean()

        # Relative Strength Index (RSI)
        elif name == 'RSI':
            series = args[0]
            period = int(args[1])
            delta = series.diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
            rs = gain / loss
            return 100 - (100 / (1 + rs))
        
        # Volume helper
        elif name == 'VOLUME':
            return self.df['volume']

        raise ValueError(f"Unknown Indicator: {name}")