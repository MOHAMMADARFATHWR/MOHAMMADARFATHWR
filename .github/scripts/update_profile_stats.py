#!/usr/bin/env python3
"""Generate a self-hosted SVG metrics card from the public GitHub REST API."""
import html
import json
import os
import urllib.request
from collections import Counter
from datetime import datetime, timezone

OWNER = "MOHAMMADARFATHWR"
OUTPUT = "assets/stats/profile-stats.svg"


def fetch(url):
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "profile-stats-workflow",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def esc(value):
    return html.escape(str(value), quote=True)


def main():
    profile = fetch(f"https://api.github.com/users/{OWNER}")
    repos = fetch(f"https://api.github.com/users/{OWNER}/repos?type=owner&per_page=100")
    repos = [repo for repo in repos if not repo.get("fork") and not repo.get("archived")]
    stars = sum(repo.get("stargazers_count", 0) for repo in repos)
    languages = Counter(repo.get("language") for repo in repos if repo.get("language"))
    top_language = languages.most_common(1)[0][0] if languages else "Exploring"
    metrics = [
        ("PUBLIC REPOSITORIES", str(profile.get("public_repos", len(repos)))),
        ("FOLLOWERS", str(profile.get("followers", 0))),
        ("STARS ACROSS PROJECTS", str(stars)),
        ("TOP LANGUAGE", top_language),
    ]
    colors = ["#a5b4fc", "#67e8f9", "#c4b5fd", "#86efac"]
    cards = []
    for index, (label, value) in enumerate(metrics):
        x = 24 + index * 232
        cards.append(
            f'<g><rect x="{x}" y="84" width="216" height="100" rx="16" fill="#1e293b"/>'
            f'<text x="{x + 18}" y="116" fill="#94a3b8" font-family="Segoe UI,Arial,sans-serif" font-size="12" font-weight="700" letter-spacing="1">{esc(label)}</text>'
            f'<text x="{x + 18}" y="157" fill="{colors[index]}" font-family="Segoe UI,Arial,sans-serif" font-size="29" font-weight="700">{esc(value)}</text></g>'
        )
    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 210" role="img" aria-labelledby="title desc">'
        '<title id="title">GitHub profile statistics</title>'
        f'<desc id="desc">Public repositories, followers, stars, and top language for {esc(OWNER)}.</desc>'
        '<rect width="960" height="210" rx="22" fill="#101827"/>'
        '<text x="28" y="48" fill="#e2e8f0" font-family="Segoe UI,Arial,sans-serif" font-size="22" font-weight="700">GitHub, at a glance</text>'
        + "".join(cards)
        + f'<text x="28" y="202" fill="#64748b" font-family="Segoe UI,Arial,sans-serif" font-size="11">Updated {esc(updated)} · Source: GitHub public API</text></svg>'
    )
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    with open(OUTPUT, "w", encoding="utf-8", newline="\n") as output:
        output.write(svg)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
