# Sign-off report

## Results observed in the preparation environment

- Five business rule/storage tests passed: FAQ routing/pricing, incomplete order, approval and invoice, rejection, marketing routing.
- Six LangGraph integration/fault-injection tests skipped because dependencies were not available. Dependency installation was attempted but the package index did not provide LangGraph.
- Python compilation passed for all source and test files.
- `git check-ignore .env team.log data/orders.csv` confirmed all three exclusions in a temporary local Git repository.
- No real `.env`, runtime `team.log` or order data is included in the archive.

## Pending on the student's computer

- Install dependencies and run all tests.
- Run the live Groq examples and record the actual five outcomes. The exact five original assignment cases were not supplied; the scenarios in README are representative replacements.
- Run `app.py --break-rules` and inspect the real log. Run `break_demo.py` to reliably demonstrate a recursion failure. No claim is made that these were executed here.
- Push to the student's GitHub repository. No repository URL/access was provided, so no remote push was performed.
test_1_customer_question (test_core.SignOff.test_1_customer_question) ... ok
test_2_incomplete_order (test_core.SignOff.test_2_incomplete_order) ... ok
test_3_approved_order (test_core.SignOff.test_3_approved_order) ... ok
test_4_rejected_order (test_core.SignOff.test_4_rejected_order) ... ok
test_5_marketing (test_core.SignOff.test_5_marketing) ... ok
test_1_question (test_graph.GraphTests.test_1_question) ... skipped 'Install requirements.txt to run LangGraph integration tests'
test_2_incomplete (test_graph.GraphTests.test_2_incomplete) ... skipped 'Install requirements.txt to run LangGraph integration tests'
test_3_approve (test_graph.GraphTests.test_3_approve) ... skipped 'Install requirements.txt to run LangGraph integration tests'
test_4_decline (test_graph.GraphTests.test_4_decline) ... skipped 'Install requirements.txt to run LangGraph integration tests'
test_5_marketing (test_graph.GraphTests.test_5_marketing) ... skipped 'Install requirements.txt to run LangGraph integration tests'
test_break_rules (test_graph.GraphTests.test_break_rules) ... skipped 'Install requirements.txt to run LangGraph integration tests'

----------------------------------------------------------------------
Ran 11 tests in 0.002s

OK (skipped=6)
