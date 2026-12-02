"""Real LangGraph routing, with fake sales/marketing model outputs (no API calls)."""
import csv
import importlib.util
import tempfile
import unittest
import uuid
from pathlib import Path
from core import operation_update

AVAILABLE = all(importlib.util.find_spec(m) for m in ("langgraph", "langchain", "dotenv", "langchain_groq"))
ORDER = {"name": "Test Customer", "item": "chocolate cake", "qty": 2,
         "date": "Friday", "eggless": True, "total": 1300}

@unittest.skipUnless(AVAILABLE, "Install requirements.txt to run LangGraph integration tests")
class GraphTests(unittest.TestCase):
    def setUp(self):
        from team import build_graph
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)/"orders.csv"
        def fake_sales(state):
            result = {"done": state.get("done", []) + ["sales"], "reply": "Customer answered"}
            if state["message"] == "complete order":
                result["order"] = ORDER.copy()
            return result
        def fake_marketing(state):
            return {"done": ["marketing"], "post": "Fresh plum cake!", "reply": "Draft post"}
        self.workers = {"sales": fake_sales, "marketing": fake_marketing,
                        "operations": lambda state: operation_update(state, self.path)}
        self.graph = build_graph(workers=self.workers)
        self.config = {"configurable": {"thread_id": str(uuid.uuid4())}, "recursion_limit": 15}

    def run_message(self, msg):
        return self.graph.invoke({"message": msg, "done": []}, self.config)

    def test_1_question(self):
        result = self.run_message("Price of cupcakes?")
        self.assertEqual(result["done"], ["sales"])
        self.assertFalse(self.path.exists())

    def test_2_incomplete(self):
        result = self.run_message("I want a cake")
        self.assertNotIn("order", result)
        self.assertFalse(result.get("__interrupt__"))

    def test_3_approve(self):
        from langgraph.types import Command
        pending = self.run_message("complete order")
        self.assertTrue(pending.get("__interrupt__"))
        self.assertFalse(self.path.exists())
        result = self.graph.invoke(Command(resume="yes"), self.config)
        self.assertIn("Rs 1300", result["invoice"])
        with self.path.open(newline="") as f:
            self.assertEqual(len(list(csv.DictReader(f))), 1)

    def test_4_decline(self):
        from langgraph.types import Command
        self.assertTrue(self.run_message("complete order").get("__interrupt__"))
        result = self.graph.invoke(Command(resume="no"), self.config)
        self.assertFalse(result["approved"])
        self.assertNotIn("invoice", result)
        self.assertFalse(self.path.exists())

    def test_5_marketing(self):
        result = self.run_message("Owner: write a post")
        self.assertEqual(result["done"], ["marketing"])
        self.assertIn("post", result)
        self.assertFalse(self.path.exists())

    def test_break_rules(self):
        from team import build_graph
        from langgraph.errors import GraphRecursionError
        graph = build_graph(use_code_rules=False, decide=lambda s: ("sales", "forced repeated decision"), workers=self.workers)
        self.config["recursion_limit"] = 6
        with self.assertLogs("team", level="INFO") as logs:
            with self.assertRaises(GraphRecursionError):
                graph.invoke({"message": "complete order", "done": []}, self.config)
        self.assertGreaterEqual(sum("NO CODE RULES" in x for x in logs.output), 2)
        self.assertFalse(self.path.exists())
