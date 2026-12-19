"""Signale tout commit de `main` qui n'est pas une fusion de PR.

Pendant l'amorçage (sprints 0 à 5), GitHub ne protège pas `main` : ce contrôle
rend visible un push direct. Une fusion de PR se reconnaît à son sujet :
« Merge pull request #N » ou un squash terminé par « (#N) ».
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys

FUSION = re.compile(r"^Merge pull request #\d+|\(#\d+\)$")


def commits_suspects(journal: str, premier_commit: str | None = None) -> list[str]:
    suspects: list[str] = []
    for ligne in journal.splitlines():
        if not ligne.strip():
            continue
        sha, _, sujet = ligne.partition(" ")
        if premier_commit and sha.startswith(premier_commit):
            continue
        if not FUSION.search(sujet.strip()):
            suspects.append(f"{sha[:10]} {sujet.strip()}")
    return suspects


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("intervalle", help="Par exemple <avant>..<après> d'un push")
    parser.add_argument("--premier-commit", help="Commit initial admis sans PR")
    args = parser.parse_args(argv)
    journal = subprocess.run(
        ["git", "log", "--first-parent", "--format=%H %s", args.intervalle],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    suspects = commits_suspects(journal, args.premier_commit)
    if suspects:
        print("Commits sur main sans PR :", file=sys.stderr)
        for s in suspects:
            print(f"  {s}", file=sys.stderr)
        return 1
    print("main : seulement des fusions de PR.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
