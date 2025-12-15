# Algorithmic Trading Pipeline: NLP to Backtest

This project implements a complete Domain-Specific Language (DSL) pipeline, translating plain English trading ideas into executable strategy logic and generating a detailed backtest report. It fulfills all requirements of the assignment by integrating AI translation, formal parsing, code execution, and simulation.

## 🚀 Getting Started (End-to-End Demo)

The `main.py` script automatically runs the full pipeline, demonstrating all 6 parts of the assignment in sequence.

### 1. Setup

The first step is to create and activate a virtual environment to manage dependencies cleanly, followed by installing the required libraries.

**A. Create and Activate Virtual Environment**

```bash
# 1. Create the environment (name it 'venv')
python3 -m venv venv

# 2. Activate the environment
# macOS / Linux:
source venv/bin/activate
# Windows (Command Prompt):
venv\Scripts\activate
```

**B. Install Dependencies**

```bash
# 3. Install all required Python packages
pip install -r requirements.txt
```

**C. API Key Setup (Crucial for Part 1 - NL Parser):**
The Gemini API key must be saved in a file named **`.env`** in the root directory of this project.

1.  Create a file named **`.env`**
2.  Inside, add your key using the exact variable name the SDK expects:
    ```text
    GEMINI_API_KEY=YOUR_KEY_HERE
    ```

*(The system will automatically load this variable to enable the Natural Language translation.)*

### 2\. Run the Full Pipeline

This command executes the entire flow, from reading the English rule to printing the final performance report.

```bash
python3 src/main.py
```

-----

## 📐 DSL Specification and Design (Part 2 Deliverable)

This section documents the formal language the system understands, ensuring clarity and fulfilling the DSL design document requirement.

### A. Core Strategy Structure

The DSL requires two clear, mandatory sections for defining logic:

```
ENTRY: CONDITION [AND/OR CONDITION]
EXIT: CONDITION [AND/OR CONDITION]
```

### B. Supported Operators

We support standard comparisons and specific operators for cross-over detection.

| Operator | Meaning |
| :--- | :--- |
| `>`, `<`, `>=`, `<=`, `==` | Standard Comparisons |
| `CROSSED_ABOVE` | Left series moves from below to above the Right series. |
| `CROSSED_BELOW` | Left series moves from above to below the Right series. |

### C. Indicators and Functions

Indicators are structured as functions (e.g., `NAME(Series, Period)`), allowing for easy extension.

  * `SMA(Series, Period)`: Simple Moving Average. Example: `SMA(CLOSE, 50)`
  * `RSI(Series, Period)`: Relative Strength Index. Example: `RSI(CLOSE, 14)`
  * **Lookbacks:** Past data access is supported: `CLOSE[1]` (yesterday's close).

### D. Architectural Assumptions

  * **Data Source:** Synthetic data is used (as permitted by the assignment) to ensure all indicators (like SMA/RSI) have sufficient history to calculate correctly.
  * **Default Interpretation:** Unspecified "price" in English input is defaulted to `CLOSE`.

-----

## 🛠️ Project Architecture (Modularity)

The project is designed with clear modularity, separating each step of the pipeline.

| Module | Assignment Part | Function |
| :--- | :--- | :--- |
| `src/nl_parser.py` | Part 1 | Converts English to the Structured JSON object. |
| `src/json_to_dsl.py` | Part 6, Step 2 | Converts the JSON object to the DSL String (The bridge to the Parser). |
| `src/ast_parser.py` | Part 3 | Parses the DSL string and builds the execution plan (AST). |
| `src/strategy_executor.py` | Part 4 | Executes the AST logic on market data to generate boolean signals. |
| `src/backtester.py` | Part 5 | Simulates trades, manages positions, and calculates PnL/Drawdown. |

-----

## ✅ Unit Testing

To verify correctness, two robust test suites are provided:

| Test File | Verification Scope |
| :--- | :--- |
| `tests/test_executor_complex.py` | Validates that complex rules (Indicators, Booleans, Crossovers) are correctly translated from AST to signals. |
| `tests/test_backtester.py` | Validates that the simulator correctly handles profit/loss calculations, compounding, and drawdown math. |

