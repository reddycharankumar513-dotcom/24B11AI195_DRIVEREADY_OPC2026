"""LangGraph workflow for BEKERY's Day 8 team."""
import logging
from typing import Literal

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field
from typing_extensions import TypedDict

from core import choose_route
from agents import decline, marketing, operations, owner_approval, sales

log = logging.getLogger("team")


class OrderData(TypedDict):
    name: str
    email: str
    item: str
    qty: int
    date: str
    eggless: bool
    total: int


class TeamState(TypedDict, total=False):
    message: str
    reply: str
    order: OrderData
    approved: bool
    invoice: str
    post: str
    done: list[str]
    next: Literal["marketing", "sales", "operations", "FINISH"]


class Decision(BaseModel):
    next: Literal["marketing", "sales", "operations", "FINISH"]
    reason: str = Field(description="One short reason")


def supervisor(state):
    nxt, why = choose_route(state)
    log.info("supervisor -> %s (%s)", nxt, why)
    return {"next": nxt}


def route(state):
    return state["next"]


def after_approval(state):
    return "operations" if state["approved"] else "decline"


def build_graph(use_code_rules=True, decide=None, workers=None):
    """Allow injected workers for tests; all orders still require owner approval."""
    nodes = {
        "sales": sales,
        "marketing": marketing,
        "owner_approval": owner_approval,
        "operations": operations,
        "decline": decline,
    }
    nodes.update(workers or {})
    builder = StateGraph(TeamState)
    builder.add_node("supervisor", supervisor)
    for name, worker in nodes.items():
        builder.add_node(name, worker)
    builder.add_edge(START, "supervisor")
    builder.add_conditional_edges(
        "supervisor",
        route,
        {
            "sales": "sales",
            "marketing": "marketing",
            "operations": "owner_approval",
            "FINISH": END,
        },
    )
    builder.add_conditional_edges(
        "owner_approval", after_approval, {"operations": "operations", "decline": "decline"}
    )
    for name in ("sales", "marketing", "operations", "decline"):
        builder.add_edge(name, "supervisor")
    return builder.compile(checkpointer=InMemorySaver())


graph = build_graph()
