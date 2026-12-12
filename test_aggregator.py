from app.aggregator import run_code_review

buggy_diff = """
@@ -0,0 +1,2 @@
+def divide(a, b):
+    return a / b
"""

print("\n========== RUNNING COMPLETE CODE REVIEW ==========\n")

results = run_code_review(buggy_diff)

for agent_name, report in results.items():
    print(f"\n========== {agent_name.upper()} ==========\n")
    print(report)