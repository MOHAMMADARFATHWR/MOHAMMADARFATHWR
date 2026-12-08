#!/usr/bin/env python3
"""Refresh the profile README table from the owner's recently authored commits."""
import datetime as dt
import html
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request

OWNER = "MOHAMMADARFATHWR"
README = "README.md"
START = "<!-- RECENT-PROJECTS:START -->"
END = "<!-- RECENT-PROJECTS:END -->"
API = "https://api.github.com"
TOKEN = os.environ.get("GITHUB_TOKEN")


def get_json(url):
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "profile-recent-projects-workflow",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        if exc.code == 409:
            return []
        raise


def clean(value):
    value = html.unescape(value or "")
    value = re.sub(r"\s+", " ", value).strip()
    return value.replace("|", "\\|")


def main():
    repos = get_json(
        f"{API}/users/{OWNER}/repos?type=owner&sort=pushed&direction=desc&per_page=100"
    )
    projects = []
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=180)

    for repo in repos:
        if repo.get("archived") or repo.get("fork") or repo["name"].lower() == OWNER.lower():
            continue
        full_name = repo["full_name"]
        commits_url = (
            f"{API}/repos/{urllib.parse.quote(full_name, safe='/')}/commits"
            f"?author={urllib.parse.quote(OWNER)}&per_page=1"
        )
        commits = get_json(commits_url)
        if not commits:
            continue
        commit = commits[0]
        authored = commit.get("commit", {}).get("author", {}).get("date")
        if not authored:
            continue
        when = dt.datetime.fromisoformat(authored.replace("Z", "+00:00"))
        if when < cutoff:
            continue
        message = clean(commit.get("commit", {}).get("message", "").splitlines()[0])
        description = clean(repo.get("description")) or clean(repo.get("language")) or "Active project"
        projects.append({
            "name": repo["name"],
            "url": repo["html_url"],
            "description": description,
            "date": when,
            "message": message,
        })

    projects.sort(key=lambda item: item["date"], reverse=True)
    projects = projects[:10]

    lines = [
        START,
        "<!-- Updated automatically from recent commits authored by this account. -->",
        "| Project | What it is | Latest work | Updated |",
        "| --- | --- | --- | --- |",
    ]
    if projects:
        for project in projects:
            name = clean(project["name"])
            desc = project["description"]
            message = project["message"]
            date = project["date"].strftime("%Y-%m-%d")
            lines.append(f"| [{name}]({project['url']}) | {desc} | {message} | {date} |")
    else:
        lines.append("| No recent public activity found | — | — | — |")
    lines.append(END)
    block = "\n".join(lines)

    with open(README, "r", encoding="utf-8") as file:
        readme = file.read()
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
    if not pattern.search(readme):
        raise RuntimeError("Generated project table markers are missing from README.md")
    updated = pattern.sub(lambda _: block, readme, count=1)
    if updated != readme:
        with open(README, "w", encoding="utf-8", newline="\n") as file:
            file.write(updated)
        print(f"Updated README with {len(projects)} active repositories.")
    else:
        print("README project table is already current.")


if __name__ == "__main__":
    main()
