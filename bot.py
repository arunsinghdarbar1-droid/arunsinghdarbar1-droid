"""Maintain one open GitHub status issue using only Python's standard library."""
import json
import os
from datetime import datetime, timezone
from urllib.error import HTTPError
from urllib.request import Request, urlopen

TITLE = "Daily repository status"
MARKER = "<!-- daily-issue-report:v1 -->"


def api(method, path, payload=None):
    """Call the current repository's REST API without logging credentials."""
    url = f"{os.environ['GITHUB_API_URL']}/repos/{os.environ['GITHUB_REPOSITORY']}{path}"
    headers = {
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json",
    }
    data = json.dumps(payload).encode() if payload is not None else None
    request = Request(url, data=data, headers=headers, method=method)
    try:
        with urlopen(request, timeout=30) as response:
            return json.load(response)
    except HTTPError as error:
        raise SystemExit(f"GitHub {method} {path} failed (HTTP {error.code})") from error


def open_issues():
    # GitHub returns pull requests alongside issues. Skip them on every page.
    page = 1
    while True:
        rows = api("GET", f"/issues?state=open&per_page=100&page={page}")
        for row in rows:
            if "pull_request" not in row:
                yield row
        if len(rows) < 100:
            return
        page += 1


def main():
    status = None
    count = unassigned = 0
    for issue in open_issues():
        # Never overwrite a human's issue just because its title matches.
        if (issue["user"]["login"] == "github-actions[bot]"
                and (issue.get("body") or "").startswith(MARKER)):
            if status is not None:
                raise SystemExit("Multiple bot reports found. Close the duplicate first.")
            status = issue["number"]
            continue
        count += 1
        if not issue["assignees"]:
            unassigned += 1

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    body = (
        f"{MARKER}\nUpdated {now}\n\n"
        f"- Open issues excluding this report: **{count}**\n"
        f"- Unassigned issues: **{unassigned}**\n\n"
        "_Automatically refreshed. Put discussion in comments._"
    )
    print(body)
    # Default to preview unless the workflow explicitly supplies false.
    if os.getenv("DRY_RUN", "true").lower() != "false":
        print("Preview only. No changes made.")
        return

    payload = {"title": TITLE, "body": body}
    if status is None:
        result = api("POST", "/issues", payload)
    else:
        result = api("PATCH", f"/issues/{status}", payload)
    print("Report saved:", result["html_url"])


if __name__ == "__main__":
    main()
