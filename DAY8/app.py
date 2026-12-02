import argparse
import logging
import uuid
from langgraph.types import Command
from langgraph.errors import GraphRecursionError
from team import build_graph

log = logging.getLogger("team")

def main():
    parser = argparse.ArgumentParser(description="Sweet Crumbs multi-agent bakery")
    parser.add_argument("--break-rules", action="store_true", help="Remove supervisor code rules and use recursion_limit=6")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s",
                        handlers=[logging.FileHandler("team.log", encoding="utf-8"), logging.StreamHandler()])
    graph = build_graph(use_code_rules=not args.break_rules)
    limit = 6 if args.break_rules else 15
    log.info("mode=%s recursion_limit=%s", "BROKEN" if args.break_rules else "SAFE", limit)
    print("Enter a customer message or start with 'Owner:' for a marketing draft. Type quit to stop.")
    print("Each message is a new request. Include all order details in one message.")
    while True:
        try:
            msg = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if msg.lower() == "quit":
            break
        if not msg:
            continue
        config = {"configurable": {"thread_id": str(uuid.uuid4())}, "recursion_limit": limit}
        try:
            result = graph.invoke({"message": msg, "done": []}, config)
            while result.get("__interrupt__"):
                o = result["__interrupt__"][0].value["order"]
                print(f"OWNER, approve? {o['name']} · {o['qty']} x {o['item']} · {o['date']} · Rs {o['total']}")
                answer = input("yes / no: ").strip().lower()
                while answer not in ("yes", "y", "no", "n"):
                    answer = input("Please enter yes or no: ").strip().lower()
                result = graph.invoke(Command(resume=answer), config)
            print("Bot:", result.get("reply", "No response was produced. Please contact the owner."))
        except GraphRecursionError:
            log.exception("GraphRecursionError: recursion_limit=%s", limit)
            print("Bot: Sorry, that took longer than expected. Please check with the owner before retrying an order.")
        except (EOFError, KeyboardInterrupt):
            break
        except Exception:
            log.exception("request failed")
            print("Bot: Sorry, something went wrong. Please check with the owner before retrying an order.")

if __name__ == "__main__":
    main()
