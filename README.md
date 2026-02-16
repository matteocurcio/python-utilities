# Python Utilities

Small, focused scripts I use in post-production workflows.

## Scripts

### 1) Resolve transcript cleaner

Takes a DaVinci Resolve transcript export and produces readable dialogue by:
- removing timecode lines
- mapping `Speaker 1` / `Speaker 2` to names
- merging consecutive blocks from the same speaker

Run:
```bash
python3 scripts/clean_transcript.py input.txt -o output.txt --s1 "Name1" --s2 "Name2"
```

### 2) Movie folder renamer (TMDb)

Scans a folder of movie directories and renames each directory to:
`Movie Title (YYYY)` using The Movie Database (TMDb).

Setup:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export TMDB_API_KEY="..."
```

Run (dry run first):
```bash
python3 scripts/movie_rename.py "/path/to/movies" --dry-run
```

