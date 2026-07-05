import contextvars
import math
from datetime import date

from langchain_core.tools import tool
from sqlalchemy import text

from database import engine
from services.rag import search_similar_chunks

# The chat router sets this to the AUTHENTICATED user's id before invoking the
# agent. Tools use this trusted value instead of any user_id the LLM might
# fabricate, so the model can never read another user's data.
current_user_id: contextvars.ContextVar["int | None"] = contextvars.ContextVar(
    "current_user_id", default=None
)


def _resolve_user_id(passed) -> int:
    """Prefer the server-set trusted user id; fall back to the passed arg."""
    trusted = current_user_id.get()
    if trusted is not None:
        return int(trusted)
    return int(passed)


@tool
def get_spending_by_category(user_id: int, month: str) -> str:
    """Get the user's total spending per category for a given month.

    Args:
        user_id: The user's numeric id.
        month: Target month in 'YYYY-MM' format, e.g. '2026-06'.
    """
    uid = _resolve_user_id(user_id)
    try:
        period = date.fromisoformat(f"{month}-01")
    except ValueError:
        return f"Invalid month '{month}'. Please use 'YYYY-MM' format."

    with engine.connect() as conn:
        rows = conn.execute(
            text(
                """
                SELECT COALESCE(t.category, 'uncategorized') AS category,
                       SUM(t.amount) AS total
                FROM transactions t
                JOIN accounts a ON a.id = t.account_id
                WHERE a.user_id = :uid
                  AND date_trunc('month', t.transaction_date)
                      = date_trunc('month', CAST(:period AS date))
                GROUP BY 1
                ORDER BY total DESC
                """
            ),
            {"uid": uid, "period": period.isoformat()},
        ).mappings().all()

    if not rows:
        return f"No transactions found for {month}."
    lines = [f"- {r['category']}: ${float(r['total']):,.2f}" for r in rows]
    total = sum(float(r["total"]) for r in rows)
    return (
        f"Spending by category for {month} (source: transactions table):\n"
        + "\n".join(lines)
        + f"\nTotal: ${total:,.2f}"
    )


@tool
def simulate_savings_goal(user_id: int, monthly_amount: float, target: float) -> str:
    """Estimate how many months it takes to reach a savings target.

    Args:
        user_id: The user's numeric id.
        monthly_amount: Amount the user can save per month.
        target: The savings target amount to reach.
    """
    uid = _resolve_user_id(user_id)
    if monthly_amount <= 0:
        return "The monthly saving amount must be greater than zero."

    with engine.connect() as conn:
        current = conn.execute(
            text("SELECT COALESCE(SUM(current_amount), 0) FROM goals WHERE user_id = :uid"),
            {"uid": uid},
        ).scalar()

    already_saved = float(current or 0)
    months = math.ceil(target / monthly_amount)
    return (
        f"Saving ${monthly_amount:,.2f}/month, it would take about {months} month(s) "
        f"to reach ${target:,.2f}. This user has ${already_saved:,.2f} saved across "
        f"existing goals. (source: goals table + calculation)"
    )


@tool
def get_recent_anomalies(user_id: int) -> str:
    """List the user's most recently flagged anomalous transactions.

    Args:
        user_id: The user's numeric id.
    """
    uid = _resolve_user_id(user_id)
    with engine.connect() as conn:
        rows = conn.execute(
            text(
                """
                SELECT t.transaction_date, t.merchant_name, t.amount, t.category,
                       f.anomaly_score, f.reason
                FROM anomaly_flags f
                JOIN transactions t ON t.id = f.transaction_id
                JOIN accounts a ON a.id = t.account_id
                WHERE a.user_id = :uid
                ORDER BY f.created_at DESC
                LIMIT 10
                """
            ),
            {"uid": uid},
        ).mappings().all()

    if not rows:
        return "No anomalies have been flagged for this user."
    lines = [
        f"- {r['transaction_date']} {r['merchant_name']} "
        f"(${float(r['amount']):,.2f}, {r['category']}): {r['reason']}"
        for r in rows
    ]
    return "Recent flagged anomalies (source: anomaly_flags table):\n" + "\n".join(lines)


@tool
def search_financial_knowledge(query: str) -> str:
    """Search the financial-literacy knowledge base (CFPB guides) for guidance.

    Args:
        query: The financial topic or question to look up.
    """
    results = search_similar_chunks(query, top_k=3)
    if not results:
        return "No relevant financial-literacy documents were found."
    blocks = [f"[{r['source']}] {r['chunk_text']}" for r in results]
    return (
        "Relevant financial-literacy guidance (source: rag_documents):\n\n"
        + "\n\n".join(blocks)
    )


@tool
def get_budget_status(user_id: int, month: str) -> str:
    """Compare the user's budget limits against actual spending for a month.

    Args:
        user_id: The user's numeric id.
        month: Target month in 'YYYY-MM' format, e.g. '2026-07'.
    """
    uid = _resolve_user_id(user_id)
    try:
        period = date.fromisoformat(f"{month}-01")
    except ValueError:
        return f"Invalid month '{month}'. Please use 'YYYY-MM' format."

    with engine.connect() as conn:
        budgets = conn.execute(
            text(
                "SELECT category, monthly_limit FROM budgets "
                "WHERE user_id = :uid ORDER BY category"
            ),
            {"uid": uid},
        ).mappings().all()
        spend_rows = conn.execute(
            text(
                """
                SELECT COALESCE(t.category, 'uncategorized') AS category,
                       SUM(t.amount) AS total
                FROM transactions t
                JOIN accounts a ON a.id = t.account_id
                WHERE a.user_id = :uid
                  AND date_trunc('month', t.transaction_date)
                      = date_trunc('month', CAST(:period AS date))
                GROUP BY 1
                """
            ),
            {"uid": uid, "period": period.isoformat()},
        ).mappings().all()

    if not budgets:
        return "No budgets have been set for this user."

    spent_by_cat = {r["category"]: float(r["total"]) for r in spend_rows}
    lines = []
    for b in budgets:
        category = b["category"]
        limit = float(b["monthly_limit"])
        spent = spent_by_cat.get(category, 0.0)
        status = "OVER budget" if spent > limit else "within budget"
        lines.append(
            f"- {category}: spent ${spent:,.2f} of ${limit:,.2f} limit [{status}]"
        )
    return (
        f"Budget status for {month} (source: budgets + transactions tables):\n"
        + "\n".join(lines)
    )


TOOLS = [
    get_spending_by_category,
    get_budget_status,
    simulate_savings_goal,
    get_recent_anomalies,
    search_financial_knowledge,
]
