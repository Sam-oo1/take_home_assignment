import os
from lark import Lark, Transformer

# Load the Grammar
current_dir = os.path.dirname(os.path.abspath(__file__))
grammar_path = os.path.join(current_dir, 'grammar.lark')

try:
    with open(grammar_path, 'r') as f:
        grammar = f.read()
except FileNotFoundError:
    print(f"Error: Could not find grammar file at {grammar_path}")
    grammar = ""

# The Transformer
class TradingTransformer(Transformer):
    
    # Structure
    def start(self, items):
        strategy = {'entry': items[0]}
        # Check if exit block exists (items length > 1)
        if len(items) > 1:
            strategy['exit'] = items[1]
        else:
            strategy['exit'] = []
        return strategy

    def entry_block(self, items):
        return items[0]

    def exit_block(self, items):
        return items[0]

    # Logic 
    def or_expr(self, items):
        if len(items) == 1: return items[0]
        node = items[0]
        for item in items[1:]:
            node = {'type': 'logic', 'operator': 'OR', 'left': node, 'right': item}
        return node

    def and_expr(self, items):
        if len(items) == 1: return items[0]
        node = items[0]
        for item in items[1:]:
            node = {'type': 'logic', 'operator': 'AND', 'left': node, 'right': item}
        return node

    def atom(self, items):
        """
        Handles:  ( A OR B )  -> returns inner logic
        Handles:  Comparison  -> returns comparison
        """
        if len(items) == 1:
            return items[0] 
        else:
            return items[1] # The expression inside the brackets ( item[0] is '(' )

    # Values 
    def comparison(self, items):
        return {
            'type': 'comparison',
            'left': items[0],
            'operator': str(items[1]),
            'right': items[2]
        }

    def function(self, items):
        name = str(items[0])
        args = items[1] if len(items) > 1 else []
        return {'type': 'function', 'name': name, 'params': args}

    def arguments(self, items):
        return items

    def var(self, items):
        name = str(items[0])
        lookback = int(items[1]) if len(items) > 1 else 0
        return {'type': 'variable', 'name': name, 'lookback': lookback}

    def number(self, items):
        val = items[0]
        try:
            return int(val)
        except ValueError:
            return float(val)

# Initialize
parser = Lark(grammar, parser='lalr', transformer=TradingTransformer())

def parse_dsl(dsl_text):
    try:
        return parser.parse(dsl_text)
    except Exception as e:
        print(f"Syntax Error: {e}")
        return None