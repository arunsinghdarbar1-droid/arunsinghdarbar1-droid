"""Maintain one open GitHub status issue using only Python's standard library."""
import json
import os
from datetime import datetime, timezone
from urllib.parse import quote
from urllib.error import HTTPError
from urllib.request import Request, urlopen

TITLE = "Daily repository status"
MARKER = "<!-- daily-issue-report:v1 -->"


def api(method, path, payload=None, *, public=False):
    """Call the current repository's REST API without logging credentials."""
    url = f"{os.environ['GITHUB_API_URL']}/repos/{os.environ['GITHUB_REPOSITORY']}{path}"
    if public:
        url = os.environ["GITHUB_API_URL"] + path
    headers = {
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json",
    }
    if public:
        del headers["Authorization"]  # Public GitHub data only.
    data = json.dumps(payload).encode() if payload is not None else None
    request = Request(url, data=data, headers=headers, method=method)
    try:
        with urlopen(request, timeout=30) as response:
            return json.load(response)
    except HTTPError as error:
        raise RuntimeError(f"GitHub {method} {path} failed (HTTP {error.code})") from error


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


def public_pages(path):
    """Read all pages for public portfolio data."""
    page = 1
    while True:
        rows = api("GET", f"{path}&per_page=100&page={page}", public=True)
        yield from rows
        if len(rows) < 100:
            break
        page += 1


def build_status(name, branch):
    """Inspect only the latest default-branch push run, never infer all CI passed."""
    path = f"/repos/{name}/actions/runs?event=push&branch={quote(branch, safe='')}&per_page=1"
    try:
        runs = api("GET", path, public=True)["workflow_runs"]
    except RuntimeError as error:
        print(error)
        return "unavailable", None
    if not runs:
        return "no push run", None
    run = runs[0]
    state = run["conclusion"] or run["status"]
    link = f"https://github.com/{name}/actions/runs/{run['id']}"
    failure = state in {"failure", "timed_out", "action_required", "startup_failure"}
    return f"[{state}]({link})", link if failure else None


def portfolio():
    """Rank public work without copying user-authored issue text into reports."""
    owner = os.environ["GITHUB_REPOSITORY"].split("/")[0]
    rows, tasks = [], []
    now = datetime.now(timezone.utc)
    for repo in public_pages(f"/users/{owner}/repos?type=owner&sort=full_name"):
        name = repo["full_name"]
        if (repo["private"] or repo["archived"] or repo["disabled"]
                or repo["owner"]["login"] != owner):
            continue
        url = f"https://github.com/{name}"
        project = repo["name"]
        state, failure = build_status(name, repo["default_branch"])
        if failure:
            tasks.append((0, 0, f"Investigate [{project} push run]({failure})"))
        try:
            items = list(public_pages(f"/repos/{name}/issues?state=open"))
        except RuntimeError as error:
            print(error)
            rows.append(f"| [{project}]({url}) | ? | ? | ? | {state} |")
            continue
        issues = pulls = stale = 0
        for item in items:
            if name == os.environ["GITHUB_REPOSITORY"] and is_report(item):
                continue
            age = (now - datetime.fromisoformat(item["updated_at"].replace("Z", "+00:00"))).days
            number = item["number"]
            if "pull_request" in item:
                pulls += 1
                if item.get("draft"):
                    continue
                stale += int(age >= 7)
                rank, action, route = 1, "Review", "pull"
            else:
                issues += 1
                bug = any(label["name"].lower() == "bug" for label in item["labels"])
                rank, action, route = (2 if bug else 3), "Triage", "issues"
            tasks.append((rank, -age, f"{action} [{project} #{number}]({url}/{route}/{number}) · {age}d since update"))
        rows.append(f"| [{project}]({url}) | {issues} | {pulls} | {stale} | {state} |")

    queue = [f"{i}. {task}" for i, (_, _, task) in enumerate(sorted(tasks)[:5], 1)]
    return "\n".join([
        "### Next actions", *(queue or ["No actionable items in available data."]),
        "", "### Public projects", "| Project | Issues | PRs | Idle PRs | Latest push run |",
        "|---|---:|---:|---:|---|", *rows, "",
        "Idle = non-draft PR unchanged for 7+ days. Push run = latest single workflow "
        "on the default branch. Missing data is marked ? or unavailable.",
    ])


def is_report(issue):
    return ((issue.get("user") or {}).get("login") == "github-actions[bot]"
            and (issue.get("body") or "").startswith(MARKER))


def main():
    status = None
    count = unassigned = 0
    for issue in open_issues():
        # Never overwrite a human's issue just because its title matches.
        if is_report(issue):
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
        f"- Profile repo open issues excluding this report: **{count}**\n"
        f"- Unassigned issues: **{unassigned}**\n\n"
        f"{portfolio()}\n\n"
        "_Automatically refreshed. Put discussion in comments._"
    )
    print(body)
    if summary := os.getenv("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as output:
            print(body, file=output)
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

