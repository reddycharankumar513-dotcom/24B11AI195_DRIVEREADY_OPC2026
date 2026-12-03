"""Business rules and local CSV fallback for BEKERY."""
import csv
import re
from pathlib import Path

BUSINESS_NAME = "BEKERY"
MENU = {"plum cake": 500, "chocolate cake": 650, "cupcake": 80}
ORDER_FIELDS = ("name", "email", "item", "qty", "date", "eggless", "total")


def choose_route(state):
    done = state.get("done", [])
    if "approved" in state or "operations" in done:
        return "FINISH", "owner decision already handled"
    if "marketing" in done:
        return "FINISH", "marketing draft complete"
    if "sales" in done:
        if state.get("order"):
            return "operations", "complete order requires owner approval"
        return "FINISH", "customer answered or details requested"
    if state["message"].strip().lower().startswith("owner:"):
        return "marketing", "owner request"
    return "sales", "customer request"


def price(item, qty=1):
    item = item.lower().strip()
    if item not in MENU:
        raise ValueError("Unknown menu item")
    if type(qty) is not int or qty < 1:
        raise ValueError("Quantity must be a positive integer")
    return MENU[item] * qty


def validated_order(order):
    if not isinstance(order, dict):
        raise ValueError("Missing order")
    for key in ("name", "email", "date"):
        if not isinstance(order.get(key), str) or not order[key].strip():
            raise ValueError(f"Missing {key}")
    email = order["email"].strip()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError("Invalid email")
    if type(order.get("eggless")) is not bool:
        raise ValueError("Eggless or regular choice required")
    item = order.get("item")
    if not isinstance(item, str):
        raise ValueError("Missing item")
    item = item.lower().strip()
    total = price(item, order.get("qty"))
    return {
        "name": order["name"].strip(),
        "email": email,
        "item": item,
        "qty": order["qty"],
        "date": order["date"].strip(),
        "eggless": order["eggless"],
        "total": total,
    }


def save_order_csv(order, path="data/orders.csv"):
    """Append one validated, owner-approved order to the local CSV."""
    order = validated_order(order)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists() or path.stat().st_size == 0
    with path.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=ORDER_FIELDS)
        if new:
            writer.writeheader()
        writer.writerow(order)


def approval_value(decision):
    return str(decision).strip().lower() in ("yes", "y")


def operation_update(state, persist=None):
    if state.get("approved") is not True:
        raise PermissionError("Explicit owner approval required")
    if "operations" in state.get("done", []):
        raise RuntimeError("Order already processed in this request")
    order = validated_order(state.get("order"))
    (persist or save_order_csv)(order)
    invoice = (
        f"INVOICE · {BUSINESS_NAME}\n{order['name']} · {order['email']} · "
        f"{order['qty']} x {order['item']}"
        f"{' (eggless)' if order['eggless'] else ''} · pickup {order['date']}\n"
        f"Total: Rs {order['total']}"
    )
    return {
        "invoice": invoice,
        "reply": f"Confirmed, {order['name']}!\n{invoice}",
        "done": state.get("done", []) + ["operations"],
    }
