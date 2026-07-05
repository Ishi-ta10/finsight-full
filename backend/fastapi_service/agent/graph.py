import os
from datetime import date

from decouple import config
from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent

from agent.tools import TOOLS

# langchain-groq reads GROQ_API_KEY from the environment; load it via decouple.
os.environ.setdefault("GROQ_API_KEY", config("GROQ_API_KEY", default=""))

GROQ_MODEL = config("GROQ_MODEL", default="llama-3.3-70b-versatile")

SYSTEM_PROMPT = """You are FinSight, a personal finance assistant.

You have tools that read the user's REAL financial data and a financial
literacy knowledge base. Follow these rules strictly:
- For ANY factual claim about the user's finances (spending, budgets,
  anomalies, savings projections), you MUST call the appropriate tool. Never
  guess, estimate, or invent numbers.
- For general financial-literacy questions, call search_financial_knowledge and
  base your answer on the retrieved guidance.
- Always briefly cite which tool or data source informed your answer
  (e.g. "based on your transactions" or "per CFPB guidance").
- If a tool returns no data, say so plainly instead of fabricating an answer.
- Be concise, friendly, and specific with amounts.
"""

# Instantiated once at import. ChatGroq stores the key here but only contacts
# Groq when the agent is actually invoked. A small non-zero temperature makes
# the model less likely to get stuck emitting a malformed tool call.
llm = ChatGroq(model=GROQ_MODEL, temperature=0.1)

agent = create_react_agent(llm, TOOLS, prompt=SYSTEM_PROMPT)

# Groq occasionally returns a 400 `tool_use_failed` when the model emits a tool
# call in a format its parser rejects; retrying usually succeeds.
_MAX_ATTEMPTS = 2


def _extract_tools_used(messages) -> list[str]:
    tools_used: list[str] = []
    for m in messages:
        for call in getattr(m, "tool_calls", None) or []:
            name = call.get("name") if isinstance(call, dict) else getattr(call, "name", None)
            if name:
                tools_used.append(name)
    return tools_used


def run_agent(message: str, user_id: int) -> tuple[str, list[str]]:
    """Run the agent synchronously; returns (reply_text, tool_names_used).

    The user_id and current month are surfaced to the model so it can pass them
    to tools (the tools still enforce the trusted user id via a context var).
    Retries transient Groq tool-parsing errors and degrades gracefully so the
    chat endpoint always returns a reply instead of a 500.
    """
    today = date.today()
    contextual_message = (
        f"[System note: the current user_id is {user_id}. Today is "
        f"{today.isoformat()} (current month is {today.strftime('%Y-%m')}). "
        f"Use this exact user_id and month for any tool that needs them.]"
        f"\n\n{message}"
    )
    payload = {"messages": [{"role": "user", "content": contextual_message}]}

    for attempt in range(_MAX_ATTEMPTS):
        try:
            result = agent.invoke(payload)
            messages = result.get("messages", [])
            reply = (
                messages[-1].content
                if messages
                else "Sorry, I couldn't generate a response."
            )
            if not isinstance(reply, str):
                reply = str(reply)
            return reply, _extract_tools_used(messages)
        except Exception as exc:  # noqa: BLE001 - degrade gracefully on any LLM error
            print(f"[agent] attempt {attempt + 1} of {_MAX_ATTEMPTS} failed: {exc}")

    return (
        "Sorry — I had trouble completing that request against the AI model "
        "(the tool call could not be parsed). Please try rephrasing.",
        [],
    )
