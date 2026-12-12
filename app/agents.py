import json

from app.ai_reviewer import ask_model

def get_agent_response(prompt, agent_name, max_attempts=2):
    """
    Get and validate AI response with limited retries.
    """

    last_error = "Unknown AI response error."

    for attempt in range(max_attempts):

        try:
            result = ask_model(prompt)

            if not isinstance(result, str) or not result.strip():
                raise ValueError("Empty AI response.")

            result = result.strip()

            # Remove Markdown code fences
            if result.startswith("```"):
                result = result.replace("```json", "", 1)
                result = result.replace("```", "").strip()

            parsed = json.loads(result)

            if not isinstance(parsed, dict):
                raise ValueError("Response must be a JSON object.")

            if not isinstance(parsed.get("findings"), list):
                raise ValueError("Missing findings list.")

            if not all(
                isinstance(item, dict)
                for item in parsed["findings"]
            ):
                raise ValueError("Invalid finding format.")

            return parsed

        except Exception as error:

            last_error = str(error).split("Response:")[0][:200]

            print(
                f"{agent_name}: Attempt {attempt + 1} failed "
                f"({type(error).__name__})"
            )

        # Only one short retry instruction
        if attempt < max_attempts - 1:
            prompt += """

Return ONLY valid JSON in this format:
{"findings": []}

Include genuine findings if present. Do not include Markdown.
"""

    print(f"{agent_name} failed after {max_attempts} attempts.")

    return {
        "findings": [],
        "error": f"{agent_name} failed: {last_error}"
    }    
    

def bug_detection_agent(diff):
    """
    Agent 1: Detect actual bugs and return structured JSON findings.
    """

    prompt = f"""
Review this code diff for actual bugs only.

Check for:
1. Logic errors
2. Incorrect calculations
3. Boundary conditions
4. Runtime exceptions

Rules:
1. Report only issues supported by the code.
2. Do not report security, performance, or style issues.
3. Do not invent filenames or line numbers.
4. Use the changed file's filename when it is visible in the diff.
5. Use a line number only when it can be determined from the diff.
6. Do not include your reasoning process.
7. Return valid JSON only. Do not use Markdown code fences.

Return this exact JSON structure:

{{
  "findings": [
    {{
      "category": "Bug",
      "severity": "High",
      "file": "filename or null",
      "line": null,
      "issue": "Short issue title",
      "explanation": "What goes wrong and when",
      "suggested_fix": "Practical fix"
    }}
  ]
}}

Severity must be one of: Critical, High, Medium, Low.

Use an empty findings array if no bugs are found.
Use null when the filename or line number cannot be determined.
Keep the response concise.

CODE DIFF:
{diff}
"""

    return get_agent_response(prompt, "Bug Detection")


def security_review_agent(diff):
    """
    Agent 2: Detect security vulnerabilities and return structured findings.
    """

    prompt = f"""
You are a specialized Application Security Review Agent.

Analyze the code diff ONLY for genuine security vulnerabilities, including:
1. SQL injection
2. Command injection
3. Cross-site scripting (XSS)
4. Authentication and authorization flaws
5. Hardcoded passwords, API keys, or secrets
6. Path traversal and unsafe file access
7. Insecure deserialization
8. Exposure of sensitive information
9. Other demonstrable security vulnerabilities

Rules:
1. Report only security vulnerabilities supported by the code.
2. Do not report ordinary bugs, runtime exceptions, or performance issues.
3. Do not invent vulnerabilities or assume unsupported application behavior.
4. Explain the vulnerability, its potential impact, and a practical fix.
5. Do not include your reasoning process.
6. Return valid JSON only. Do not use Markdown code fences.
7. Keep the response concise.

Return this exact JSON structure:

{{
  "findings": [
    {{
      "category": "Security",
      "severity": "Critical",
      "file": null,
      "line": null,
      "issue": "Short issue title",
      "explanation": "Explain the vulnerability and its impact",
      "suggested_fix": "Practical fix"
    }}
  ]
}}

Severity must be one of: Critical, High, Medium, Low.
Use an empty findings array if no security vulnerabilities are found.
Use null when the filename or line number cannot be determined.

CODE DIFF:
{diff}
"""

    return get_agent_response(prompt, "Security Review")





def error_handling_agent(diff):
    """
    Agent 3: Detect error-handling problems and return structured findings.
    """

    prompt = f"""
You are a specialized Python code review agent focused exclusively on error handling.

Analyze the supplied code diff ONLY for genuine error-handling issues, including:
- Missing exception handling where necessary
- Exceptions that may cause unexpected application failures
- Incorrect try/except usage
- Exceptions caught and silently ignored
- Incorrect error propagation
- Missing resource cleanup when errors occur

IMPORTANT RULES:
1. Report only issues supported by the supplied code.
2. Do not invent application requirements or behavior.
3. Do not report every possible exception as a bug.
4. Explain the issue and suggest a practical fix.
5. Do not report security, performance, or general code quality issues.
6. Do not claim to have executed tests.
7. Return valid JSON only, without Markdown code fences.
8. Do not include your reasoning process.

Return this exact JSON structure:
{{
  "findings": [
    {{
      "category": "Error Handling",
      "severity": "High",
      "file": null,
      "line": null,
      "issue": "Short issue title",
      "explanation": "Explain the error-handling problem and its impact",
      "suggested_fix": "Practical fix"
    }}
  ]
}}

Severity must be one of: Critical, High, Medium, Low.
Use an empty findings array if no error-handling issues are found.
Use null when the filename or line number cannot be determined.

CODE DIFF:
{diff}
"""

    return get_agent_response(prompt, "Error Handling")



def performance_review_agent(diff):
    """
    Agent 4: Detect performance problems and return structured findings.
    """

    prompt = f"""
You are a specialized Performance Review Agent.

Analyze the supplied code diff ONLY for meaningful performance issues:
- Inefficient algorithms and excessive time complexity
- Unnecessary repeated calculations
- Redundant loops or operations
- Excessive memory usage
- Unnecessary database or API calls
- Other demonstrable performance bottlenecks

Rules:
1. Report only issues supported by the supplied code.
2. Do not invent performance problems.
3. Explain the performance impact and suggest a practical fix.
4. Do not repeat unrelated bug, security, or error-handling findings.
5. Do not claim to have executed benchmarks or tests.
6. Do not include your reasoning process.
7. Return valid JSON only, without Markdown code fences.
8. Keep findings concise.

Return this exact JSON structure:
{{
  "findings": [
    {{
      "category": "Performance",
      "severity": "Medium",
      "file": null,
      "line": null,
      "issue": "Short issue title",
      "explanation": "Explain the performance problem and its impact",
      "suggested_fix": "Practical fix"
    }}
  ]
}}

Severity must be one of: Critical, High, Medium, Low.
Use an empty findings array if no meaningful performance issues are found.
Use null when the filename or line number cannot be determined.

CODE DIFF:
{diff}
"""

    return get_agent_response(prompt, "Performance Review")



def code_quality_agent(diff):
    """
    Agent 5: Review code quality and maintainability.
    """

    prompt = f"""
You are a specialized Code Quality Review Agent.

Analyze the supplied code diff ONLY for meaningful code quality issues:
- Unclear or misleading variable and function names
- Readability and maintainability problems
- Unnecessary code duplication
- Poor separation of responsibilities
- Violations of established coding conventions
- Missing documentation where genuinely useful

Rules:
1. Report only meaningful issues supported by the supplied code.
2. Do not invent problems.
3. Do not treat personal style preferences as defects.
4. Do not repeat bug, security, error-handling, or performance findings.
5. Explain the issue and suggest a practical fix.
6. Do not include your reasoning process.
7. Return valid JSON only, without Markdown code fences.
8. Keep findings concise.

Return this exact JSON structure:
{{
  "findings": [
    {{
      "category": "Code Quality",
      "severity": "Low",
      "file": null,
      "line": null,
      "issue": "Short issue title",
      "explanation": "Explain the code quality problem",
      "suggested_fix": "Practical fix"
    }}
  ]
}}

Severity must be one of: Critical, High, Medium, Low.
Use an empty findings array if no meaningful code quality issues are found.
Use null when the filename or line number cannot be determined.

CODE DIFF:
{diff}
"""

    return get_agent_response(prompt, "Code Quality")