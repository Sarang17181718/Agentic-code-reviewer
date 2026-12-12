from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from app.github_service import (
    get_pr_diff,
    post_pr_comment,
    format_review_comment
)
from app.aggregator import run_code_review

app = FastAPI()

@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>AI Code Reviewer</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background: #f4f6f9;
                margin: 0;
                padding: 40px;
            }

            .container {
                max-width: 800px;
                margin: auto;
                background: white;
                padding: 30px;
                border-radius: 12px;
                box-shadow: 0 4px 12px #0001;
            }

            h1 {
                color: #263b80;
                text-align: center;
            }

            input, button {
                width: 100%;
                padding: 12px;
                margin-top: 12px;
                box-sizing: border-box;
                border-radius: 6px;
            }

            input {
                border: 1px solid #ccc;
            }

            button {
                background: #263b80;
                color: white;
                border: none;
                cursor: pointer;
                font-size: 16px;
            }

            button:hover {
                background: #17275c;
            }

            pre {
                background: #f1f3f5;
                padding: 15px;
                border-radius: 8px;
                white-space: pre-wrap;
                overflow-wrap: anywhere;
            }

            #results {
                margin-top: 25px;
            }
            .summary {
                display: flex;
                gap: 15px;
                margin: 20px 0;
            }
            
            .card {
                flex: 1;
                background: #eef1ff;
                padding: 15px;
                border-radius: 8px;
                text-align: center;
            }
            
            .agent-card {
                background: white;
                border: 1px solid #ddd;
                padding: 18px;
                margin: 15px 0;
                border-radius: 10px;
            }

            .agent-card h3 {
                color: #263b80;
            }

            .finding {
                background: #fff5f5;
                padding: 12px;
                margin-top: 10px;
                border-left: 4px solid #dc3545;
                border-radius: 5px;
            }

            .severity {
                color: #dc3545;
                font-weight: bold;
            }

            .success {
                color: green;
            }

            .failed {
                color: red;
            }

                      
            
        </style>
    </head>

    <body>
        <div class="container">

            <h1>🤖 AI Code Reviewer</h1>

            <p>Automatically review your GitHub Pull Requests using five AI agents.</p>

            <input id="owner" placeholder="GitHub Username" value="Sarang17181718">

            <input id="repo" placeholder="Repository Name" value="localrepo">

            <input id="pr" type="number" placeholder="Pull Request Number" value="2">

            <button onclick="startReview()">Start AI Review</button>

            <div id="results"></div>

        </div>

        <script>
            async function startReview() {

                const owner = document.getElementById("owner").value.trim();
                const repo = document.getElementById("repo").value.trim();
                const pr = document.getElementById("pr").value;

                const results = document.getElementById("results");

                if (!owner || !repo || !pr || Number(pr) < 1) {
                    results.textContent = "Please enter valid repository details.";
                    return;
                }

                results.textContent = "⏳ AI agents are reviewing your code...";

                try {

                    const response = await fetch(
                        `/review/${encodeURIComponent(owner)}/${encodeURIComponent(repo)}/${pr}`
                    );

                    const data = await response.json();

                    if (!response.ok) {
                        throw new Error(data.detail || "Review failed.");
                    }

                    results.innerHTML = "<h2>Review Results</h2>";

                    const summary = data.results.summary;

                    results.innerHTML += `
                        <div class="summary">
                            <div class="card">
                                <h2>${summary.unique_findings ?? 0}</h2>
                                <p>Unique Findings</p>
                            </div>
                    
                            <div class="card">
                                <h2>${summary.total_agents}</h2>
                                <p>Total Agents</p>
                            </div>

                            <div class="card">
                                <h2 class="success">${summary.completed}</h2>
                                <p>Completed</p>
                            </div>

                            <div class="card">
                                <h2 class="failed">${summary.failed}</h2>
                                <p>Failed</p>
                            </div>
                        </div>
                    `;

                    const reviews = data.results.reviews;

                    for (const [agent, result] of Object.entries(reviews)) {

                        const card = document.createElement("div");
                        card.className = "agent-card";

                        const heading = document.createElement("h3");
                        heading.textContent = agent.replaceAll("_", " ").toUpperCase();
                        card.appendChild(heading);

                        const status = document.createElement("p");
                        status.textContent = "Status: " + result.status;
                        status.className = result.status;
                        card.appendChild(status);

                        const findings = result.report?.findings || [];if (result.status === "failed") {
                            const error = document.createElement("p");
                            error.textContent = result.report?.error || "Review failed.";
                            card.appendChild(error);
                        }

                        results.appendChild(card);

                        if (result.status === "failed") {
                            const error = document.createElement("p");
                            error.textContent = result.report?.error || "Review failed.";
                            card.appendChild(error);
                        }
                        else if (findings.length === 0) {
                            const message = document.createElement("p");
                            message.textContent = "No issues found.";
                            message.className = "success";
                            card.appendChild(message);
                        }

                        findings.forEach(finding => {

                            const item = document.createElement("div");
                            item.className = "finding";

                            const details = [
                                ["Issue", finding.issue],
                                ["Severity", finding.severity],
                                ["File", finding.file],
                                ["Line", finding.line],
                                ["Explanation", finding.explanation],
                                ["Suggested Fix", finding.suggested_fix]
                            ];

                            details.forEach(([label, value]) => {
                                if (value !== null && value !== undefined) {
                                    const paragraph = document.createElement("p");
                                    paragraph.textContent = label + ": " + value;
                                    item.appendChild(paragraph);
                                }
                            });

                            card.appendChild(item);
                        });

                        results.appendChild(card);
                    }
                    
                    
                    // Display unique findings only once
                    const combinedFindings = data.results.combined_findings || [];

                    const heading = document.createElement("h2");
                    heading.textContent = "Consolidated Findings";
                    results.appendChild(heading);

                    if (combinedFindings.length === 0) {
                        const message = document.createElement("p");
                        message.textContent = "No issues found.";
                        message.className = "success";
                        results.appendChild(message);
                    }

                    combinedFindings.forEach(item => {
                        const finding = item.finding;

                        const card = document.createElement("div");
                        card.className = "finding";

                        const details = [
                            ["Issue", finding.issue],
                            ["Severity", finding.severity],
                            ["File", finding.file],
                            ["Line", finding.line],
                            ["Explanation", finding.explanation],
                            ["Suggested Fix", finding.suggested_fix],
                            ["Detected By", item.detected_by.join(", ")]
                        ];

                        details.forEach(([label, value]) => {
                            if (value !== null && value !== undefined) {
                                const paragraph = document.createElement("p");
                                paragraph.textContent = label + ": " + value;
                                card.appendChild(paragraph);
                            }
                        });

                        results.appendChild(card);
                    });



                    if (data.github_comment_url) {
                        const link = document.createElement("a");
                        link.href = data.github_comment_url;
                        link.target = "_blank";
                        link.rel = "noopener noreferrer";
                        link.textContent = "View GitHub Comment";
                        results.appendChild(link);
                    }

                } catch (error) {
                    results.textContent = "Error: " + error.message;
                }
            }
        </script>

    </body>
    </html>
    """




@app.get("/review/{owner}/{repo}/{pr_number}")
def review_pull_request(owner: str, repo: str, pr_number: int):
    try:
        files = get_pr_diff(owner, repo, pr_number)

        if not files:
            return {
                "message": "No changed files found in this pull request.",
                "results": {}
            }

        diff = ""

        for file in files:
            diff += f"\nFile: {file['filename']}\n"
            diff += file.get("patch", "")
            diff += "\n"

        results = run_code_review(diff)
        
        comment = format_review_comment(results)

        comment_result = post_pr_comment(
            owner,
            repo,
            pr_number,
            comment
        )

        return {
            "repository": f"{owner}/{repo}",
            "pull_request": pr_number,
            "results": results,
            "github_comment_url": comment_result["html_url"],
            "message": "AI review completed and comment posted successfully!"
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
