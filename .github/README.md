# Profile repository maintenance

This repository powers the GitHub profile at [@MOHAMMADARFATHWR](https://github.com/MOHAMMADARFATHWR). The root `README.md` is the profile page; the workflows and scripts below keep its changing sections fresh.

## Repository map

| Path | Purpose |
| --- | --- |
| `assets/profile/` | Light and dark profile-card artwork |
| `assets/graphics/` | Header, footer, stack orbit, and contribution illustration |
| `assets/stats/profile-stats.svg` | Self-hosted GitHub metrics card displayed in the README |
| `profile-3d-contrib/` | Generated contribution illustrations |
| `scripts/update_recent_projects.py` | Finds recent commits across public owned repositories and updates the README table |
| `scripts/update_profile_stats.py` | Builds the self-hosted stats card from GitHub's public REST API |
| `workflows/` | Scheduled and event-driven generators |

## Scheduled jobs

All times below are UTC. GitHub Actions can delay scheduled jobs during periods of high load.

| Workflow | Trigger | Output |
| --- | --- | --- |
| `refresh-recent-projects.yml` | Sunday 00:00; manual dispatch; new issue, review, or discussion comment on this profile repository | Replaces the marked recent-projects block in `README.md` |
| `refresh-profile-stats.yml` | Sunday 00:15; manual dispatch | Updates `assets/stats/profile-stats.svg` |
| `profile-3d-contrib.yml` | Daily 18:00; manual dispatch | Regenerates contribution SVGs on `main` |
| `workflows/snake.yml` | Daily 00:00; push to `main`; manual dispatch | Publishes light and dark snake SVGs to the `output` branch |

The comment triggers are scoped to this repository. GitHub Actions does not send another repository's comment events to these workflows automatically.

## Editing the README

Keep the `RECENT-PROJECTS:START` and `RECENT-PROJECTS:END` markers intact. The recent-projects script replaces everything between those markers. To change the table's format, update both the template in `scripts/update_recent_projects.py` and the surrounding explanation in the root README.

Profile images use repository-relative paths, so keep asset paths in the README in sync when moving files. The stats card is local to this repository and does not rely on an external stats-card service.
