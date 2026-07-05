"""Manual end-to-end test for the FinSight AI pipeline (no pytest).

Run from backend/fastapi_service/ with the service venv active AND both
servers running (Django :8000, FastAPI :8001):

    python test_e2e.py            # auto-detects the seeded 'testuser'
    python test_e2e.py 2          # or pass an explicit user_id

It exercises:
  1) POST /anomaly/scan/{user_id}  -> prints newly flagged transactions
  2) POST /chat/message (x3)       -> prints replies AND which tools the
     LangGraph agent actually invoked (so you can confirm real tool-calling)
"""

import json
import sys
import urllib.error
import urllib.request

from sqlalchemy import text

from database import engine

FASTAPI_URL = "http://127.0.0.1:8001"

QUESTIONS = [
    "How much did I spend on dining this month?",
    "Am I on track with my budgets?",
    "What's a good way to start building an emergency fund?",
]


def resolve_user_id() -> int | None:
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        return int(sys.argv[1])
    with engine.connect() as conn:
        row = conn.execute(
            text("SELECT id FROM auth_user WHERE username = :u"),
            {"u": "testuser"},
        ).first()
    return int(row[0]) if row else None


def post(path: str, payload: dict | None = None) -> dict:
    data = json.dumps(payload or {}).encode("utf-8")
    req = urllib.request.Request(
        FASTAPI_URL + path,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        return json.loads(resp.read().decode("utf-8"))


def section(title: str) -> None:
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def main() -> None:
    user_id = resolve_user_id()
    if user_id is None:
        print("Could not find 'testuser'. Run the Django seed_data command first.")
        return
    print(f"Using test user_id = {user_id}")

    section("1) ANOMALY SCAN  ->  POST /anomaly/scan/{user_id}")
    try:
        res = post(f"/anomaly/scan/{user_id}")
        print(f"newly_flagged_count = {res.get('newly_flagged_count')}")
        for f in res.get("flagged", []):
            score = f.get("anomaly_score")
            score_str = f"{score:.3f}" if isinstance(score, (int, float)) else str(score)
            print(
                f"  - {f.get('transaction_date')}  {f.get('merchant_name')}  "
                f"${f.get('amount')}  [{f.get('category')}]  score={score_str}"
            )
            print(f"      reason: {f.get('reason')}")
        if not res.get("flagged"):
            print("  (nothing newly flagged — may already be flagged from a prior run)")
    except urllib.error.HTTPError as e:
        print(f"HTTP {e.code}: {e.read().decode(errors='ignore')}")
    except Exception as e:  # noqa: BLE001
        print(f"ERROR: {e}")

    section("2) CHAT  ->  POST /chat/message  (watch tools_used)")
    for q in QUESTIONS:
        print(f"\nQ: {q}")
        try:
            res = post("/chat/message", {"user_id": user_id, "message": q})
            tools = res.get("tools_used") or []
            print(f"   tools_used: {tools if tools else '(NONE — LLM answered without a tool!)'}")
            print(f"   A: {res.get('reply', '')}")
        except urllib.error.HTTPError as e:
            print(f"   HTTP {e.code}: {e.read().decode(errors='ignore')}")
        except Exception as e:  # noqa: BLE001
            print(f"   ERROR: {e}")

    print("\nDone.")


if __name__ == "__main__":
    main()
