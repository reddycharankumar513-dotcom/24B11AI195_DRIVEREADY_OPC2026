"""Reproducible, API-free LangGraph fault injection. Does not write order data."""
import logging
import uuid
from langgraph.errors import GraphRecursionError
from team import build_graph

def fake_sales(state):
    logging.getLogger("team").info("sales: complete_order=True (test fixture)")
    return {"done": state.get("done", []) + ["sales"], "reply": "Awaiting approval",
            "order": {"name": "Test Customer", "item": "chocolate cake", "qty": 2,
                      "date": "Friday", "eggless": True, "total": 1300}}

def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s",
                        handlers=[logging.FileHandler("team.log", encoding="utf-8"), logging.StreamHandler()])
    graph = build_graph(use_code_rules=False, decide=lambda s: ("sales", "forced repeated decision"),
                        workers={"sales": fake_sales})
    try:
        graph.invoke({"message": "I am Test Customer. Order 2 eggless chocolate cakes for Friday.", "done": []},
                     {"configurable": {"thread_id": str(uuid.uuid4())}, "recursion_limit": 6})
    except GraphRecursionError:
        logging.getLogger("team").exception("GraphRecursionError: recursion_limit=6")
        print("Expected failure: repeated routing, no order saved. Inspect team.log.")
        return
    raise AssertionError("Expected a recursion error")

if __name__ == "__main__":
    main()
