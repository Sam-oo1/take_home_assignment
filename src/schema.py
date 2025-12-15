from pydantic import BaseModel, Field
from typing import Union, List, Optional, Annotated

# Core Component: A Single Trading Condition 
class Condition(BaseModel):
    """
    Represents a single comparison unit.
    Now includes subgroup flags to handle parentheses like '(A OR B)'.
    """
    left: str = Field(description="The left side (e.g., 'close').")
    operator: str = Field(description="The operator (e.g., '>').")
    right: Union[str, float, int] = Field(description="The right side (e.g., 'SMA(close, 20)').")
    logic: Optional[str] = Field(None, description="Logic connecting to the NEXT rule (AND/OR).")
    subgroup_start: bool = Field(False, description="Set to True if this rule starts a grouped block (starts with '(' ).")
    subgroup_end: bool = Field(False, description="Set to True if this rule ends a grouped block (ends with ')' ).")

# Overall Strategy Structure 
class StrategyRules(BaseModel):
    """
    The container for Entry and Exit rules.
    """
    entry: Annotated[
        List[Condition], 
        Field(min_length=1, description="List of entry conditions.")
    ]
    exit: List[Condition] = Field(description="List of exit conditions.")