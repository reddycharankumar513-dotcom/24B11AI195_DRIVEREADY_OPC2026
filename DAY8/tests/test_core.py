import csv
import tempfile
import unittest
from pathlib import Path
from core import choose_route, price, operation_update, approval_value, validated_order

ORDER = {"name": "Test Customer", "item": "chocolate cake", "qty": 2,
         "date": "Friday", "eggless": True, "total": 1300}

class SignOff(unittest.TestCase):
    def test_1_customer_question(self):
        self.assertEqual(choose_route({"message": "Price of 2 cupcakes?", "done": []})[0], "sales")
        self.assertEqual(price("cupcake", 2), 160)
        self.assertEqual(choose_route({"message": "Price?", "done": ["sales"]})[0], "FINISH")

    def test_2_incomplete_order(self):
        self.assertEqual(choose_route({"message": "I want a cake", "done": ["sales"]})[0], "FINISH")
        with self.assertRaises(ValueError):
            validated_order({"item": "cupcake", "qty": 1})
        with self.assertRaises(ValueError):
            price("cupcake", 0)

    def test_3_approved_order(self):
        state = {"message": "Order", "done": ["sales"], "order": ORDER}
        self.assertEqual(choose_route(state)[0], "operations")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"orders.csv"
            with self.assertRaises(PermissionError):
                operation_update(state, path)
            self.assertFalse(path.exists())
            state["approved"] = approval_value("yes")
            state.update(operation_update(state, path))
            self.assertIn("Rs 1300", state["invoice"])
            self.assertEqual(choose_route(state)[0], "FINISH")
            with self.assertRaises(RuntimeError):
                operation_update(state, path)
            with path.open(newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["total"], "1300")

    def test_4_rejected_order(self):
        state = {"message": "Order", "done": ["sales"], "order": ORDER, "approved": approval_value("no")}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"orders.csv"
            with self.assertRaises(PermissionError):
                operation_update(state, path)
            self.assertFalse(path.exists())
            self.assertEqual(choose_route(state)[0], "FINISH")

    def test_5_marketing(self):
        state = {"message": "Owner: write a post about plum cake", "done": []}
        self.assertEqual(choose_route(state)[0], "marketing")
        state["done"] = ["marketing"]
        self.assertEqual(choose_route(state)[0], "FINISH")

if __name__ == "__main__":
    unittest.main()
