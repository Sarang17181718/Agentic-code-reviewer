import os
import requests
from dotenv import load_dotenv

# Load variables from .env
load_dotenv(override=True)

def ask_model(prompt):
    """
    Send a prompt to OpenRouter and safely return the AI response.
    """

    api_key = os.getenv("OPENROUTER_API_KEY")

    if not api_key:
        raise ValueError("OPENROUTER_API_KEY is missing from .env")

    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        },
        json={
            "model": "openrouter/free",
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a specialized software engineering analysis engine. "
                        "Follow the task-specific instructions and return technical findings."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.1,
            "max_tokens": 2500
        },
        timeout=60
    )

    response.raise_for_status()

    result = response.json()

    choices = result.get("choices")

    if not choices:
        raise ValueError("OpenRouter returned no response choices.")

    choice = choices[0]
    message = choice.get("message", {})
    content = message.get("content")

    if not isinstance(content, str) or not content.strip():

        if choice.get("finish_reason") == "length":
            raise ValueError(
                "OpenRouter response reached the output-token limit."
            )

        raise ValueError(
            "OpenRouter returned empty content."
        )

    return content.strip()


def review_code(diff):
    """
    Review a GitHub Pull Request diff using OpenRouter.
    """

    api_key = os.getenv("OPENROUTER_API_KEY")

    if not api_key:
        raise ValueError("OPENROUTER_API_KEY is missing from .env")

    prompt = f"""
You are an experienced software engineer performing a technical code review.

Your task is to review the CODE CHANGES provided below.
Do not perform a general content safety classification.
Do not respond with labels such as "User Safety: safe".

Analyze the code for actual technical issues.

Return your response in exactly these sections:

1. BUGS
- Identify logical errors or incorrect behavior.
- If none, write "No issues found."

2. SECURITY
- Identify vulnerabilities visible in the code.
- If none, write "No issues found."

3. ERROR HANDLING
- Identify missing or incorrect error handling where relevant.
- If none, write "No issues found."

4. CODE QUALITY
- Identify meaningful maintainability or readability problems.
- Suggest improvements where appropriate.
- If none, write "No issues found."

5. PERFORMANCE
- Identify meaningful performance problems.
- If none, write "No issues found."

Rules:
- Base every finding on the supplied code.
- Do not invent bugs or vulnerabilities.
- Do not claim to have executed tests.
- Keep the review concise.
- If the diff is insufficient to determine something, state that limitation.
- Return the technical review only.

CODE DIFF:
<diff>
{diff}
</diff>
"""

    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        },
        json={
            "model": "openrouter/free",
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a technical code-review assistant. "
                        "Always review code changes and return technical "
                        "findings using the requested sections."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.1,
            "max_tokens": 1000
        },
        timeout=60
    )

    response.raise_for_status()

    result = response.json()

    if not result.get("choices"):
        raise ValueError(f"No AI response returned: {result}")

    return result["choices"][0]["message"]["content"]