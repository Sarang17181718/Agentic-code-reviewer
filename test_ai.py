from app.ai_reviewer import review_code
from app.github_service import get_pr_diff

# GitHub repository details
owner = "Sarang17181718"
repo = "localrepo"
pr_number = 1

# Fetch changes from the GitHub Pull Request
files = get_pr_diff(owner, repo, pr_number)
from app.ai_reviewer import review_code

diff = """
@@ -0,0 +1,2 @@
+def divide(a, b):
+    return a / b
"""

result = review_code(diff)

print("\n===== AI CODE REVIEW =====\n")
print(result)