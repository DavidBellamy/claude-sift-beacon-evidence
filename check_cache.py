#!/usr/bin/env python3
"""Scan local Claude Desktop cache for Sift Science (s-cdn.anthropic.com) beacons.

Read-only. Never modifies cache files.
By default, redacts account/session IDs, chat UUIDs, and private chat titles.
"""

import argparse
import os
import re
import sys
import urllib.parse
from pathlib import Path

BEACON_RE = re.compile(rb"https://s-cdn\.anthropic\.com/images/[^\x00\s\"'<>]+")
SCRIPT_RE = re.compile(rb"https://s-cdn\.anthropic\.com/s\.js")
CHAT_UUID_RE = re.compile(r"(/chat/)[0-9a-fA-F-]+")
NON_CHAT_TITLES = {"New chat - Claude", "Claude"}


def default_cache_dirs() -> list[Path]:
    dirs: list[Path] = []
    if sys.platform == "darwin":
        dirs.append(Path.home() / "Library/Application Support/Claude/Cache/Cache_Data")
    elif sys.platform == "win32":
        appdata = os.environ.get("APPDATA")
        if appdata:
            dirs.append(Path(appdata) / "Claude/Cache/Cache_Data")
    else:
        xdg = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
        dirs.append(xdg / "Claude/Cache/Cache_Data")
    return dirs


def scan_cache(cache_dir: Path, show_titles: bool = False) -> int:
    if not cache_dir.is_dir():
        print(f"Cache directory not found: {cache_dir}", file=sys.stderr)
        return 1

    beacon_files = 0
    script_files = 0
    seen_beacons: set[tuple[str, str]] = set()
    private_titles: list[tuple[str, str]] = []
    timezones: set[str] = set()
    param_counts: list[int] = []

    for entry in cache_dir.iterdir():
        if not entry.is_file() or entry.suffix.lower() in {".md", ".py", ".txt", ".sh"}:
            continue
        try:
            data = entry.read_bytes()
        except OSError:
            continue

        if SCRIPT_RE.search(data):
            script_files += 1

        matches = BEACON_RE.findall(data)
        if not matches:
            continue

        file_had_beacon = False
        for raw in matches:
            url_str = raw.decode("utf-8", errors="ignore")
            parsed = urllib.parse.urlparse(url_str)
            qs = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
            if not qs:
                continue

            file_had_beacon = True
            param_counts.append(len(qs))
            title = qs.get("t", [""])[0]
            page_url = qs.get("u", [""])[0]
            tz = qs.get("ft", [""])[0]
            if tz:
                timezones.add(tz)

            key = (title, page_url)
            if key in seen_beacons:
                continue
            seen_beacons.add(key)

            is_chat = "/chat/" in page_url or (title and title not in NON_CHAT_TITLES)
            if is_chat:
                safe_url = CHAT_UUID_RE.sub(r"\1<REDACTED>", page_url)
                private_titles.append((title, safe_url))

        if file_had_beacon:
            beacon_files += 1

    print(f"Scanned: {cache_dir}")
    print(f"Cached s.js script files found : {script_files}")
    print(f"Beacon cache files found       : {beacon_files}")
    print(f"Unique (title, url) entries    : {len(seen_beacons)}")
    print(f"Chat/non-default entries found : {len(private_titles)}")
    if param_counts:
        print(f"Query params per beacon        : min={min(param_counts)}, max={max(param_counts)}")
    if timezones:
        print(f"Timezones reported (ft=)       : {', '.join(sorted(timezones))}")

    if private_titles:
        print("\nDetected chat/page beacons:")
        for title, safe_url in private_titles:
            if show_titles:
                print(f"  - {title} | {safe_url}")
            else:
                print(f"  - <REDACTED TITLE ({len(title)} chars)> | {safe_url}")
        if not show_titles:
            print("\nTip: re-run with --show-titles to view plaintext titles locally (do NOT share them publicly).")

    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Read-only check for Sift Science beacons in local Claude Desktop cache."
    )
    parser.add_argument(
        "--cache-dir",
        type=Path,
        help="Override the Claude Desktop Cache_Data directory.",
    )
    parser.add_argument(
        "--show-titles",
        action="store_true",
        help="Print plaintext page/chat titles locally (never paste publicly).",
    )
    args = parser.parse_args()

    if args.cache_dir:
        return scan_cache(args.cache_dir, show_titles=args.show_titles)

    dirs = default_cache_dirs()
    for d in dirs:
        if d.is_dir():
            return scan_cache(d, show_titles=args.show_titles)

    print("Could not find a Claude Desktop Cache_Data directory.", file=sys.stderr)
    print("Checked:", ", ".join(str(d) for d in dirs), file=sys.stderr)
    print("Use --cache-dir <path> to specify a custom location.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
