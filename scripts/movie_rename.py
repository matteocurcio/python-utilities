#!/usr/bin/env python3
"""Rename movie folders using TMDb.

Renames each directory inside a given folder to:
  Movie Title (YYYY)

Requires:
  - `TMDB_API_KEY` env var (or pass --api-key)
  - `tmdbv3api` installed
"""

import argparse
import os
import re

from tmdbv3api import Movie, TMDb


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", help="Folder containing movie directories")
    ap.add_argument("--dry-run", action="store_true", help="Print planned renames without applying")
    ap.add_argument("--api-key", default=os.environ.get("TMDB_API_KEY", ""), help="TMDb API key (or set TMDB_API_KEY)")
    return ap.parse_args()


def clean_folder_name(folder_name: str) -> str:
    clean_name = re.sub(r"[._-]", " ", folder_name)
    clean_name = re.sub(r"\(\d{4}\)", "", clean_name)
    clean_name = re.sub(r"\b\d{4}\b", "", clean_name)
    clean_name = re.sub(r"\b\d+p\b", "", clean_name)
    clean_name = re.sub(r"\b\d{3,4}\b", "", clean_name)
    return clean_name.strip()


def main():
    args = parse_args()
    if not args.api_key:
        raise SystemExit("Missing TMDb API key. Set TMDB_API_KEY or pass --api-key")

    tmdb = TMDb()
    tmdb.api_key = args.api_key
    movie_db = Movie()

    root = os.path.abspath(args.root)
    if not os.path.isdir(root):
        raise SystemExit(f"Not a directory: {root}")

    for entry in sorted(os.listdir(root)):
        old_path = os.path.join(root, entry)
        if not os.path.isdir(old_path):
            continue

        query = clean_folder_name(entry)
        if not query:
            continue

        try:
            res = movie_db.search(query)
        except Exception as e:
            print(f"Error searching '{query}': {e}")
            continue

        if not res:
            print(f"No match for '{entry}'")
            continue

        best = res[0]
        year = (best.release_date or "")[:4] or "????"
        new_name = f"{best.title} ({year})"
        new_path = os.path.join(root, new_name)

        if os.path.abspath(old_path) == os.path.abspath(new_path):
            continue
        if os.path.exists(new_path):
            print(f"Target exists, skipping: {new_name}")
            continue

        print(f"{entry} -> {new_name}")
        if not args.dry_run:
            os.rename(old_path, new_path)


if __name__ == "__main__":
    main()

