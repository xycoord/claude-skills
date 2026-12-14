#!/usr/bin/env python3
"""Print the exact council sign-in markdown for Gemini and/or Codex.

    python3 <this skill>/scripts/format_signin.py --gemini-url URL
    tmux capture-pane -p -J -t council-agy | python3 <this skill>/scripts/format_signin.py --gemini-pane -
    python3 <this skill>/scripts/format_signin.py --codex-url URL --codex-code CODE

Pass both Gemini and Codex options together when both judges need sign-in.
Exits 0 and prints the verbatim markdown block to paste to the user; exits 2 on
missing, malformed, or placeholder inputs.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
GOOGLE_OAUTH_RE = re.compile(r"https://accounts\.google\.com/o/oauth2/auth[^\s\"'<>]+")


def fail(message: str) -> int:
    print(f"format_signin: {message}", file=sys.stderr)
    return 2


def clean_url(raw: str) -> str:
    return re.sub(r"\s+", "", ANSI_RE.sub("", raw)).strip()


def valid_https_url(url: str) -> bool:
    if not url or "..." in url or "…" in url:
        return False
    parsed = urlparse(url)
    return parsed.scheme == "https" and bool(parsed.netloc)


def extract_gemini_url(text: str) -> str | None:
    cleaned = ANSI_RE.sub("", text)
    match = GOOGLE_OAUTH_RE.search(cleaned)
    if not match:
        return None
    return match.group(0).rstrip(".,);]")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--codex-url", help="Codex device-auth HTTPS URL")
    parser.add_argument("--codex-code", help="Codex device-auth code")
    parser.add_argument("--gemini-url", help="Full Google OAuth HTTPS URL for agy")
    parser.add_argument("--gemini-pane", help="File path or '-' for `tmux capture-pane -p -J` output")
    args = parser.parse_args()

    if bool(args.codex_url) != bool(args.codex_code):
        return fail("pass both --codex-url and --codex-code together")
    if args.gemini_url and args.gemini_pane:
        return fail("pass either --gemini-url or --gemini-pane, not both")

    blocks: list[str] = []

    if args.codex_url:
        url = clean_url(args.codex_url)
        code = ANSI_RE.sub("", args.codex_code).strip()
        if not valid_https_url(url):
            return fail(f"invalid Codex URL: {url!r}")
        if not code or any(ch.isspace() for ch in code):
            return fail(f"invalid Codex code: {code!r}")
        label = url.removeprefix("https://").rstrip("/")
        blocks.append(
            f"**Codex sign-in for the council:** open [{label}]({url}) and enter\n\n"
            f"```\n{code}\n```"
        )

    gemini_url = None
    if args.gemini_url:
        gemini_url = clean_url(args.gemini_url)
    elif args.gemini_pane:
        text = sys.stdin.read() if args.gemini_pane == "-" else Path(args.gemini_pane).read_text(encoding="utf-8")
        gemini_url = extract_gemini_url(text)
        if not gemini_url:
            return fail("could not find an accounts.google.com/o/oauth2/auth URL in the tmux pane output")

    if gemini_url is not None:
        if not valid_https_url(gemini_url) or "accounts.google.com/o/oauth2/auth" not in gemini_url:
            return fail(f"invalid Gemini OAuth URL: {gemini_url!r}")
        blocks.append(
            f"**Gemini sign-in for the council:** open [accounts.google.com/o/oauth2/auth]({gemini_url}), "
            "sign in with the Google account that has the AI plan, and paste the code it shows you back here."
        )

    if not blocks:
        return fail("nothing to format: pass --gemini-url/--gemini-pane and/or --codex-url --codex-code")

    print("\n\n".join(blocks))
    return 0


if __name__ == "__main__":
    sys.exit(main())
