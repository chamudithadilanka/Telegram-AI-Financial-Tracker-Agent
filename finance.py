
# finance.py - Multi-User Personal Finance Tracker

import sqlite3
import json
import os
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL_NAME = "openai/gpt-oss-120b:free"
DB_PATH    = "finance.db"

client = OpenAI(
    api_key  = OPENROUTER_API_KEY,
    base_url = "https://openrouter.ai/api/v1",
    default_headers = {
        "HTTP-Referer": "http://localhost",
        "X-Title":      "Finance Tracker",
    }
)

# ── Database ──────────────────────────────────────────────────
def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS salary (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id    TEXT    NOT NULL,
            amount     REAL    NOT NULL,
            month      TEXT    NOT NULL,
            year       INTEGER NOT NULL,
            created_at TEXT    NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     TEXT    NOT NULL,
            amount      REAL    NOT NULL,
            category    TEXT    NOT NULL,
            description TEXT,
            date        TEXT    NOT NULL,
            created_at  TEXT    NOT NULL
        )
    """)
    conn.commit()
    conn.close()
    print("✅ Database ready")

init_db()

# ── Tool Functions (all take user_id as first arg) ────────────

def set_salary(user_id: str, amount: float, month: str, year: int) -> str:
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "DELETE FROM salary WHERE user_id = ? AND month = ? AND year = ?",
        (user_id, month, year)
    )
    conn.execute(
        "INSERT INTO salary (user_id, amount, month, year, created_at) VALUES (?, ?, ?, ?, ?)",
        (user_id, amount, month, year, datetime.now().isoformat())
    )
    conn.commit()
    conn.close()
    return f"Salary saved: ${amount:,.2f} for {month} {year}"


def log_expense(user_id: str, amount: float, category: str, description: str, date: str = "") -> str:
    if not date:
        date = datetime.now().strftime("%Y-%m-%d")

    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO expenses (user_id, amount, category, description, date, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (user_id, amount, category, description, date, datetime.now().isoformat())
    )
    conn.commit()

    current_month = datetime.now().strftime("%B")
    current_year  = datetime.now().year
    ym            = datetime.now().strftime("%Y-%m")

    salary_row = conn.execute(
        "SELECT amount FROM salary WHERE user_id = ? AND month = ? AND year = ?",
        (user_id, current_month, current_year)
    ).fetchone()

    total_row = conn.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE user_id = ? AND substr(date, 1, 7) = ?",
        [user_id, ym]
    ).fetchone()

    conn.close()

    salary    = salary_row[0] if salary_row else 0.0
    spent     = total_row[0]
    remaining = salary - spent

    result = f"Logged ${amount:,.2f} for {category}. "
    if salary > 0:
        result += f"Spent: ${spent:,.2f} | Remaining: ${remaining:,.2f}"
    else:
        result += f"Total spent: ${spent:,.2f} (no salary set yet)"
    return result


def get_balance(user_id: str) -> str:
    current_month = datetime.now().strftime("%B")
    current_year  = datetime.now().year
    ym            = datetime.now().strftime("%Y-%m")

    conn = sqlite3.connect(DB_PATH)

    salary_row = conn.execute(
        "SELECT amount FROM salary WHERE user_id = ? AND month = ? AND year = ?",
        (user_id, current_month, current_year)
    ).fetchone()

    total_row = conn.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE user_id = ? AND substr(date, 1, 7) = ?",
        [user_id, ym]
    ).fetchone()

    conn.close()

    salary    = salary_row[0] if salary_row else 0.0
    spent     = total_row[0]
    remaining = salary - spent

    if salary == 0:
        return f"No salary set for {current_month} {current_year}. You spent ${spent:,.2f} so far."

    return (
        f"{current_month} {current_year} Snapshot\n"
        f"Salary:    ${salary:,.2f}\n"
        f"Spent:     ${spent:,.2f}\n"
        f"Remaining: ${remaining:,.2f}"
    )


def get_expense_summary(user_id: str) -> str:
    current_month = datetime.now().strftime("%B")
    current_year  = datetime.now().year
    ym            = datetime.now().strftime("%Y-%m")

    conn = sqlite3.connect(DB_PATH)

    salary_row = conn.execute(
        "SELECT amount FROM salary WHERE user_id = ? AND month = ? AND year = ?",
        (user_id, current_month, current_year)
    ).fetchone()

    rows = conn.execute(
        """
        SELECT category, SUM(amount) AS total
        FROM expenses
        WHERE user_id = ? AND substr(date, 1, 7) = ?
        GROUP BY category
        ORDER BY total DESC
        """,
        [user_id, ym]
    ).fetchall()

    conn.close()

    if not rows:
        return f"No expenses for {current_month} {current_year} yet."

    salary      = salary_row[0] if salary_row else 0.0
    total_spent = sum(r[1] for r in rows)

    lines = [f"{current_month} {current_year} Breakdown"]
    for category, total in rows:
        pct = (total / salary * 100) if salary > 0 else 0.0
        lines.append(f"  {category}: ${total:,.2f} ({pct:.1f}%)")

    lines.append(f"\nTotal: ${total_spent:,.2f}")
    if salary > 0:
        lines.append(f"Left:  ${salary - total_spent:,.2f}")

    return "\n".join(lines)


# ── Tools Schema ──────────────────────────────────────────────
tools = [
    {"type": "function", "function": {
        "name": "set_salary",
        "description": "Save user's monthly salary. Call when user mentions salary, income, earnings, paycheck.",
        "parameters": {"type": "object", "properties": {
            "amount": {"type": "number",  "description": "Salary amount"},
            "month":  {"type": "string",  "description": "Month name e.g. April"},
            "year":   {"type": "integer", "description": "4-digit year e.g. 2026"}
        }, "required": ["amount", "month", "year"]}
    }},
    {"type": "function", "function": {
        "name": "log_expense",
        "description": "Log an expense. Call when user mentions spending, paying, buying anything.",
        "parameters": {"type": "object", "properties": {
            "amount":      {"type": "number", "description": "Amount spent"},
            "category":    {"type": "string", "description": "Category: Rent, Groceries, Transport, Food, Entertainment, Health, Utilities, Subscriptions, Other"},
            "description": {"type": "string", "description": "Short description"},
            "date":        {"type": "string", "description": "Date YYYY-MM-DD, leave empty for today"}
        }, "required": ["amount", "category", "description"]}
    }},
    {"type": "function", "function": {
        "name": "get_balance",
        "description": "Get current month balance. Call when user asks how much money is left or remaining budget.",
        "parameters": {"type": "object", "properties": {}, "required": []}
    }},
    {"type": "function", "function": {
        "name": "get_expense_summary",
        "description": "Get spending breakdown by category. Call when user asks for summary or breakdown.",
        "parameters": {"type": "object", "properties": {}, "required": []}
    }},
]

TOOL_MAP = {
    "set_salary":          set_salary,
    "log_expense":         log_expense,
    "get_balance":         get_balance,
    "get_expense_summary": get_expense_summary,
}

SYSTEM_PROMPT = (
    "You are a friendly personal finance assistant on WhatsApp. "
    "Help users track income and expenses through natural conversation. "
    "Keep replies SHORT and clear — WhatsApp has no markdown. "
    "Use plain text only. No bold, no asterisks, no bullet symbols. "
    f"Today: {datetime.now().strftime('%B %d, %Y')}"
)


# ── Chat Function ─────────────────────────────────────────────
def chat(user_message: str, history: list, user_id: str) -> str:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    for turn in history:
        if isinstance(turn, dict):
            messages.append(turn)
        else:
            messages.append({"role": "user",      "content": turn[0]})
            messages.append({"role": "assistant", "content": turn[1]})

    messages.append({"role": "user", "content": user_message})

    while True:
        response = client.chat.completions.create(
            model    = MODEL_NAME,
            messages = messages,
            tools    = tools,
        )
        message = response.choices[0].message

        if message.tool_calls:
            messages.append(message)
            for tc in message.tool_calls:
                fn     = TOOL_MAP.get(tc.function.name)
                args   = json.loads(tc.function.arguments)
                # Inject user_id into every tool call automatically
                result = fn(user_id=user_id, **args) if fn else f"Unknown tool: {tc.function.name}"
                messages.append({
                    "role":         "tool",
                    "tool_call_id": tc.id,
                    "content":      result,
                })
            continue

        return message.content
