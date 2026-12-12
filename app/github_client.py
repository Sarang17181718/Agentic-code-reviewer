import os
import requests
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

headers = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json"
}

# PR number
pr_number = 1

# Get files changed in the Pull Request
files_url = f"https://api.github.com/repos/Sarang17181718/localrepo/pulls/{pr_number}/files"

response = requests.get(files_url, headers=headers)

print("Status code:", response.status_code)

files = response.json()

for file in files:
    print("\nFile:", file["filename"])
    print("Status:", file["status"])
    print("Changes:", file["changes"])

    print("\n--- CODE DIFF ---")
    print(file["patch"])
    print("-----------------")