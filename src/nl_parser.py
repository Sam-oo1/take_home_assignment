import os
import json
import re
from google import genai
from google.genai import types
from typing import Optional
from schema import StrategyRules 
from dotenv import load_dotenv

load_dotenv()

# Helper Functions (Logic/Regex Layer) 

def fix_indicator_format(text_value: str) -> str:
    """
    Standardizes the casing of indicators and fields using Regex.
    Example: 'sma(close, 20)' -> 'SMA(CLOSE, 20)'
    """
    if isinstance(text_value, str):
        # Uppercase common indicators
        text_value = re.sub(r'(?i)\b(sma|rsi|ema)\b', lambda m: m.group(1).upper(), text_value)
        # Uppercase standard fields
        text_value = re.sub(r'(?i)\b(close|open|high|low|volume)\b', lambda m: m.group(1).upper(), text_value)
        # Uppercase cross keywords if they appear inside strings
        text_value = re.sub(r'(?i)\b(x_above|x_below)\b', lambda m: m.group(1).upper(), text_value)
        
    return text_value

def standardize_condition(condition) -> None:
    """
    Applies strict DSL formatting standards to a single condition object.
    Modifies the object in-place.
    """
    # Standardize Operators
    op_map = {
        "greater than": ">", "above": ">",
        "less than": "<", "below": "<",
        "equals": "==", "equal to": "==",
        "crosses above": "CROSSED_ABOVE", 
        "crossed above": "CROSSED_ABOVE",
        "crosses below": "CROSSED_BELOW", 
        "crossed below": "CROSSED_BELOW"
    }
    
    clean_op = condition.operator.lower()
    if clean_op in op_map:
        condition.operator = op_map[clean_op]
    else:
        condition.operator = condition.operator.upper()

    # Standardize Indicators
    condition.left = fix_indicator_format(condition.left)
    condition.right = fix_indicator_format(condition.right)
    
    # Standardize Logic
    if condition.logic:
        condition.logic = condition.logic.upper()

# Main Parser Function

def parse_natural_language(english_rule: str) -> Optional[StrategyRules]:
    """
    Translates Natural Language into a Structured JSON Representation.
    
    Returns:
        StrategyRules: A Pydantic object representing the strict JSON structure.
        Returns None if parsing fails.
    """
    # Model setup
    MODEL_ID = "gemini-flash-latest"
    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("ERROR: Missing GEMINI_API_KEY env variable.")
            return None
        client = genai.Client(api_key=api_key)
    except Exception as e:
        print(f"ERROR: Initializing Gemini client: {e}")
        return None

    # Strict System Prompt
    prompt = f"""
    You are a strict algorithmic trading parser. Your sole job is to convert natural language rules into a precise JSON structure.

    ### 1. Strict Fidelity (CRITICAL)
    - **Do NOT invent rules.** If the user does not specify an Exit condition, return "exit": [].
    - Do NOT add default exits like "RSI > 70" or "Stop Loss". 
    - Only parse exactly what is written.

    ### 2. Handling Defaults
    - "price" -> 'CLOSE'
    - "volume" -> 'VOLUME'
    - "moving average" -> 'SMA' (Simple Moving Average).
    
    ### 3. Formatting Indicators
    - Format as functions: 'SMA(field, period)', 'RSI(field, period)'.
    - "50 day moving average" -> 'SMA(CLOSE, 50)'
    - "RSI below 30" -> 'RSI(CLOSE, 14)' (Default to 14 if unspecified).
    
    ### 4. Grouping & Logic
    - Use 'subgroup_start': true for opening parentheses '('.
    - Use 'subgroup_end': true for closing parentheses ')'.
    - 'logic' field must be "AND", "OR", or null.

    Natural Language Rule to Parse: "{english_rule}"
    
    Return ONLY valid JSON.
    """

    try:
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=StrategyRules,
            ),
        )
        
        # Parse JSON to Pydantic
        raw_data = json.loads(response.text)
        validated_rules = StrategyRules(**raw_data)

    except Exception as e:
        print(f"ERROR: LLM Parsing Failed: {e}")
        return None

    # Post-Processing (Refining the Structure) 
    for cond in validated_rules.entry:
        standardize_condition(cond)
        
    if validated_rules.exit:
        for cond in validated_rules.exit:
            standardize_condition(cond)

    return validated_rules

# Execution for Quick Test 
if __name__ == "__main__":
    if not os.getenv("GEMINI_API_KEY"):
        print("Please set GEMINI_API_KEY in .env")
    else:
        # Test Case
        test_rule = "Buy when Close crosses above SMA(20) and RSI is below 40."
        print(f"Input: {test_rule}\n")
        
        # This will now print the OBJECT/JSON, not the string
        result = parse_natural_language(test_rule)
        
        if result:
            print("Generated Structure (JSON):")
            print("-" * 20)
            print(result.model_dump_json(indent=4))
            print("-" * 20)