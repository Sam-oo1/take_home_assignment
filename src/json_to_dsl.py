from schema import StrategyRules

def format_condition_core(cond):
    """
    Formats the condition string (Left Op Right) and handles parentheses.
    Does NOT handle the 'logic' (AND/OR) connector.
    """
    # Build the core comparison: "CLOSE > SMA(CLOSE, 20)"
    chunk = f"{cond.left} {cond.operator} {cond.right}"
    
    # Add Parentheses if requested
    if cond.subgroup_start:
        chunk = "(" + chunk
    if cond.subgroup_end:
        chunk = chunk + ")"
    
    return chunk

def generate_dsl(strategy_rules: StrategyRules) -> str:
    """
    Takes the structured JSON and generates valid DSL text.
    Prevents 'Dangling Logic' by checking if the item is the last one.
    """
    dsl_lines = []
    
    # Build Entry Block
    entry_parts = []
    count = len(strategy_rules.entry)
    
    for i, cond in enumerate(strategy_rules.entry):
        # Get the rule string (e.g. "CLOSE > 50")
        chunk = format_condition_core(cond)
        
        # Check: Is this the LAST item?
        is_last_item = (i == count - 1)
        
        # Only add logic if it exists AND it's NOT the last item
        if cond.logic and not is_last_item:
            chunk += f" {cond.logic} "
            
        entry_parts.append(chunk)
    
    # Join them all together
    dsl_lines.append(f"ENTRY: {''.join(entry_parts)}")
    
    # Build Exit Block
    if strategy_rules.exit:
        exit_parts = []
        count_exit = len(strategy_rules.exit)
        
        for i, cond in enumerate(strategy_rules.exit):
            chunk = format_condition_core(cond)
            is_last_item = (i == count_exit - 1)
            
            if cond.logic and not is_last_item:
                chunk += f" {cond.logic} "
                
            exit_parts.append(chunk)
            
        dsl_lines.append(f"EXIT: {''.join(exit_parts)}")
        
    return "\n".join(dsl_lines)