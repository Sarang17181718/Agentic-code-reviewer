from app.agents import (
bug_detection_agent,
security_review_agent,
error_handling_agent,
performance_review_agent,
code_quality_agent
)

# Example code containing a potential bug

buggy_diff = """
@@ -0,0 +1,2 @@
+def divide(a, b):

* return a / b
  """

print("\n========== BUG DETECTION AGENT ==========\n")
print(bug_detection_agent(buggy_diff))

print("\n========== SECURITY REVIEW AGENT ==========\n")
print(security_review_agent(buggy_diff))

print("\n========== ERROR HANDLING AGENT ==========\n")
print(error_handling_agent(buggy_diff))

print("\n========== PERFORMANCE REVIEW AGENT ==========\n")
print(performance_review_agent(buggy_diff))

print("\n========== CODE QUALITY AGENT ==========\n")
print(code_quality_agent(buggy_diff))