#!/usr/bin/env python3
"""
Author: Matteo Curcio
Website: https://matteocurcio.com
Email: hello@matteocurcio.com

Description:
    Clean DaVinci Resolve transcripts by:
    - Removing timecode lines like [00:00:43:03 - 00:00:48:08]
    - Mapping 'Speaker 1' / 'Speaker 2' to user-defined names
    - Merging consecutive blocks from the same speaker

Usage:
    python3 scripts/clean_transcript.py input.txt -o output.txt --s1 "Name1" --s2 "Name2"
"""

import argparse
import re
from pathlib import Path


TIMECODE_RE = re.compile(r"^\s*\[\d{2}:\d{2}:\d{2}:\d{2}\s*-\s*\d{2}:\d{2}:\d{2}:\d{2}\]\s*$")
SPEAKER_LINE_RE = re.compile(r"^\s*(Speaker)\s+(\d+)\s*$", re.IGNORECASE)


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", type=Path, help="Input transcript text file")
    ap.add_argument("-o", "--output", type=Path, help="Output file (default: stdout)")
    ap.add_argument("--s1", default="Speaker 1", help="Name for Speaker 1")
    ap.add_argument("--s2", default="Speaker 2", help="Name for Speaker 2")
    ap.add_argument("--sep", default="\n\n", help="Separator between merged blocks")
    return ap.parse_args()


def speaker_name(raw: str, s1: str, s2: str) -> str:
    m = SPEAKER_LINE_RE.match(raw)
    if not m:
        return raw.strip()
    num = m.group(2)
    if num == "1":
        return s1
    if num == "2":
        return s2
    return f"Speaker {num}"


def clean_lines(lines, s1, s2):
    blocks = []  # list of (speaker, text_string)
    cur_speaker = None
    cur_text_parts = []

    def flush():
        nonlocal cur_speaker, cur_text_parts
        if cur_speaker is not None:
            text = " ".join(" ".join(cur_text_parts).split())
            blocks.append((cur_speaker, text))
        cur_speaker = None
        cur_text_parts = []

    i = 0
    n = len(lines)
    while i < n:
        line = lines[i].rstrip("\n")

        if TIMECODE_RE.match(line):
            i += 1
            while i < n and lines[i].strip() == "":
                i += 1
            if i >= n:
                break

            sp_line = lines[i].rstrip("\n")
            if SPEAKER_LINE_RE.match(sp_line):
                sp = speaker_name(sp_line, s1, s2)
                if cur_speaker is None:
                    cur_speaker = sp
                elif sp != cur_speaker:
                    flush()
                    cur_speaker = sp

                i += 1
                while i < n and not TIMECODE_RE.match(lines[i]):
                    txt = lines[i].strip()
                    if txt:
                        cur_text_parts.append(txt)
                    i += 1
                continue

            if sp_line.strip():
                if cur_speaker is None:
                    cur_speaker = "Unknown"
                cur_text_parts.append(sp_line.strip())
            i += 1
            continue

        if SPEAKER_LINE_RE.match(line):
            sp = speaker_name(line, s1, s2)
            if cur_speaker is None:
                cur_speaker = sp
            elif sp != cur_speaker:
                flush()
                cur_speaker = sp
        else:
            if line.strip():
                if cur_speaker is None:
                    cur_speaker = "Unknown"
                cur_text_parts.append(line.strip())
        i += 1

    flush()
    return blocks


def format_blocks(blocks, sep="\n\n"):
    out_lines = []
    last_speaker = None
    for sp, text in blocks:
        if sp != last_speaker:
            out_lines.append(f"{sp}: {text}")
            last_speaker = sp
        else:
            out_lines[-1] = out_lines[-1] + " " + text
    return sep.join(out_lines).strip() + "\n"


def main():
    args = parse_args()
    raw = args.input.read_text(encoding="utf-8").splitlines()
    blocks = clean_lines(raw, args.s1, args.s2)
    result = format_blocks(blocks, sep=args.sep)
    if args.output:
        args.output.write_text(result, encoding="utf-8")
    else:
        print(result, end="")


if __name__ == "__main__":
    main()

