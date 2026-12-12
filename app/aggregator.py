from difflib import SequenceMatcher
import re

from app.agents import (
    bug_detection_agent,
    security_review_agent,
    error_handling_agent,
    performance_review_agent,
    code_quality_agent
)


def find_duplicates(findings):
    """
    Group findings that describe the same issue
    at the same file and line.
    """

    grouped = []

    def get_issue_signature(finding):
        text = (
            str(finding.get("issue", ""))
            + " "
            + str(finding.get("explanation", ""))
        ).lower()

        text = text.replace("_", " ")

        # Detect division-by-zero issues
        if re.search(
            r"zero.?division|division by zero|dividing by zero",
            text
        ):
            return "division_by_zero"

        return text

    for finding in findings:

        if not isinstance(finding, dict):
            continue

        duplicate_found = False

        for group in grouped:

            original = group["finding"]

            same_file = (
                str(finding.get("file") or "").lower()
                == str(original.get("file") or "").lower()
            )

            line1 = finding.get("line")
            line2 = original.get("line")
            same_line = (
                line1==line2
                or line1 is None 
                or line2 is None
                
            )

            if not same_file or not same_line:
                continue

            finding_signature = get_issue_signature(finding)
            original_signature = get_issue_signature(original)

            # Exact match of recognized root causes
            same_signature = (
                finding_signature == original_signature
                and finding_signature == "division_by_zero"
            )

            # Fallback text similarity for other issues
            similarity = SequenceMatcher(
                None,
                finding_signature,
                original_signature
            ).ratio()

            if same_signature or similarity >= 0.50:

                agent = finding.get("category", "Unknown")

                if agent not in group["detected_by"]:
                    group["detected_by"].append(agent)

                duplicate_found = True
                break

        if not duplicate_found:
            grouped.append(
                {
                    "finding": finding,
                    "detected_by": [
                        finding.get("category", "Unknown")
                    ],
                }
            )

    return grouped


def run_code_review(diff):

    agents = {
        "bugs": bug_detection_agent,
        "security": security_review_agent,
        "error_handling": error_handling_agent,
        "performance": performance_review_agent,
        "code_quality": code_quality_agent
    }

    review_results = {}
    all_findings = []

    for agent_name, agent_function in agents.items():

        try:
            result = agent_function(diff)

            if isinstance(result, dict) and "error" in result:

                review_results[agent_name] = {
                    "status": "failed",
                    "report": result
                }

            elif not isinstance(result, dict):

                review_results[agent_name] = {
                    "status": "failed",
                    "report": {
                        "error": "Invalid agent response format."
                    }
                }

            else:

                review_results[agent_name] = {
                    "status": "completed",
                    "report": result
                }

                all_findings.extend(result.get("findings", []))

        except Exception:
            review_results[agent_name] = {
                "status": "failed",
                "report": {
                    "error": "Agent execution failed."
                }
            }

    unique_findings = find_duplicates(all_findings)

    return {
        "summary": {
            "total_agents": len(agents),
            "completed": sum(
                1 for r in review_results.values()
                if r["status"] == "completed"
            ),
            "failed": sum(
                1 for r in review_results.values()
                if r["status"] == "failed"
            ),
            "total_findings": len(all_findings),
            "unique_findings": len(unique_findings)
        },
        "reviews": review_results,
        "combined_findings": unique_findings
    }