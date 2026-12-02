import json
import logging
from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from core import choose_route
from agents import sales, marketing, owner_approval, operations, decline

log = logging.getLogger("team")

class OrderData(TypedDict):
    name: str       # Writes: sales; reads: owner_approval, operations, app
    item: str       # Writes: sales; reads: owner_approval, operations, app
    qty: int        # Writes: sales; reads: owner_approval, operations, app
    date: str       # Writes: sales; reads: owner_approval, operations, app
    eggless: bool   # Writes: sales; reads: owner_approval, operations, app
    total: int      # Writes: sales (computed from menu); reads: owner_approval, operations, app

class TeamState(TypedDict, total=False):
    message: str    # Writes: app; reads: supervisor, sales, marketing
    reply: str      # Writes: sales, marketing, operations, decline; reads: app
    order: OrderData # Writes: sales; reads: supervisor, owner_approval, operations
    approved: bool  # Writes: owner_approval; reads: supervisor, after_approval, operations
    invoice: str    # Writes: operations; reads: app, tests
    post: str       # Writes: marketing; reads: app, tests
    done: list[str] # Writes: app (initial), sales, marketing, operations; reads: workers, supervisor
    next: Literal["marketing", "sales", "operations", "FINISH"] # Writes: supervisor; reads: route

class Decision(BaseModel):
    next: Literal["marketing", "sales", "operations", "FINISH"]
    reason: str = Field(description="One short reason")

SUPERVISOR_PROMPT = """You manage the Sweet Crumbs team. Choose who works next.
- marketing: the OWNER asks for a post, offer or promotion text (messages starting Owner:).
- sales: a CUSTOMER asks a question or wants to order.
- operations: a complete order exists and has not been processed.
- FINISH: the request has been fully handled.
Each worker acts at most once per request."""

def llm_decide(state):
    from tools import get_llm
    summary = {"message": state["message"], "done": state.get("done", []),
               "has_order": bool(state.get("order")), "approved": state.get("approved")}
    d = get_llm().with_structured_output(Decision).invoke([
        ("system", SUPERVISOR_PROMPT), ("human", json.dumps(summary))])
    return d.next, d.reason

def supervisor(state):
    nxt, why = choose_route(state)
    log.info("supervisor -> %s (%s)", nxt, why)
    return {"next": nxt}

def route(state):
    return state["next"]

def after_approval(state):
    return "operations" if state["approved"] else "decline"

def build_graph(use_code_rules=True, decide=None, workers=None):
    """Broken mode removes supervisor code rules only; approval gate stays intact."""
    def broken_supervisor(state):
        nxt, why = (decide or llm_decide)(state)
        log.info("supervisor [NO CODE RULES] -> %s (%s)", nxt, why)
        return {"next": nxt}
    nodes = {"sales": sales, "marketing": marketing, "owner_approval": owner_approval,
             "operations": operations, "decline": decline}
    nodes.update(workers or {})  # dependency injection for tests
    builder = StateGraph(TeamState)
    builder.add_node("supervisor", supervisor if use_code_rules else broken_supervisor)
    for name, fn in nodes.items():
        builder.add_node(name, fn)
    builder.add_edge(START, "supervisor")
    builder.add_conditional_edges("supervisor", route, {"sales": "sales", "marketing": "marketing",
                                   "operations": "owner_approval", "FINISH": END})
    builder.add_conditional_edges("owner_approval", after_approval, {"operations": "operations", "decline": "decline"})
    for name in ("sales", "marketing", "operations", "decline"):
        builder.add_edge(name, "supervisor")
    return builder.compile(checkpointer=InMemorySaver())

graph = build_graph()
