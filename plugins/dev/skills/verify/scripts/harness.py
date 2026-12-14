#!/usr/bin/env python3
"""Playwright starter harness for /verify.

Sets up desktop light mode and touch-emulated phone mode (has_touch + is_mobile),
collects console errors, page errors, failed requests, and HTTP >= 400 responses,
and saves uniquely named screenshots that survive teardown.

Usage from a check script (cloud: python3; local: uv run --with playwright python):

    import sys
    sys.path.insert(0, "<verify skill>/scripts")
    from harness import verify_views

    def walk(page, shot, mode):
        page.goto("http://localhost:3000/items")
        shot("list")
        page.get_by_role("button", name="Add").click()
        shot("after-add")

    result = verify_views(walk, out="/tmp/verify-shots/my-change", handover=True)
    # Pass phone_scheme="light" if the app has no dark mode, or None to skip phone.

Quick single-URL smoke check:

    uv run --with playwright python <verify skill>/scripts/harness.py \\
        --url http://localhost:3000 --out /tmp/verify-shots/smoke --handover
"""

from __future__ import annotations

import argparse
import glob
import json
import re
import sys
from pathlib import Path
from typing import Any, Callable

from playwright.sync_api import Browser, Page, Playwright, sync_playwright


def _launch_chromium(pw: Playwright) -> Browser:
    try:
        return pw.chromium.launch()
    except Exception:
        cache = Path.home() / ".cache" / "ms-playwright"
        patterns = [
            str(cache / "chromium-*" / "chrome-linux*" / "chrome"),
            str(cache / "chromium_headless_shell-*" / "chrome-headless-shell-linux*" / "chrome-headless-shell"),
            str(cache / "chromium-*" / "chrome-mac*" / "Chromium.app" / "Contents" / "MacOS" / "Chromium"),
        ]
        found = [p for pat in patterns for p in sorted(glob.glob(pat))]
        if not found:
            raise RuntimeError("No Chromium found. Run: uv run --with playwright playwright install chromium")
        return pw.chromium.launch(executable_path=found[-1])


def _slug(name: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9._-]+", "-", name.strip()).strip("-")
    return cleaned or "shot"


def _attach_error_listeners(page: Page, mode: str, errors: list[dict[str, Any]]) -> None:
    def on_console(msg: Any) -> None:
        if msg.type == "error":
            errors.append({"mode": mode, "kind": "console.error", "text": msg.text})

    def on_pageerror(exc: Any) -> None:
        errors.append({"mode": mode, "kind": "pageerror", "text": str(exc)})

    def on_requestfailed(req: Any) -> None:
        failure = req.failure
        errors.append({
            "mode": mode,
            "kind": "requestfailed",
            "url": req.url,
            "method": req.method,
            "error": failure if isinstance(failure, str) else getattr(failure, "error_text", str(failure)),
        })

    def on_response(resp: Any) -> None:
        if resp.status >= 400:
            errors.append({
                "mode": mode,
                "kind": "http_error",
                "status": resp.status,
                "url": resp.url,
            })

    page.on("console", on_console)
    page.on("pageerror", on_pageerror)
    page.on("requestfailed", on_requestfailed)
    page.on("response", on_response)


def verify_views(
    walk: Callable[[Page, Callable[..., Path], str], None],
    out: str | Path,
    *,
    phone_scheme: str | None = "dark",
    handover: bool = False,
    full_page: bool = False,
    context_kwargs: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Run `walk(page, shot, mode)` on desktop light and touch phone views."""
    out_dir = Path(out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    scale = 2 if handover else 1

    views: list[tuple[str, dict[str, Any]]] = [
        ("desktop-light", {
            "viewport": {"width": 1280, "height": 800},
            "color_scheme": "light",
            "device_scale_factor": scale,
        }),
    ]
    if phone_scheme is not None:
        views.append((f"phone-{phone_scheme}", {
            "viewport": {"width": 390, "height": 844},
            "has_touch": True,
            "is_mobile": True,
            "color_scheme": phone_scheme,
            "device_scale_factor": scale,
        }))

    shots: list[str] = []
    errors: list[dict[str, Any]] = []
    extra = dict(context_kwargs or {})

    with sync_playwright() as p:
        browser = _launch_chromium(p)
        try:
            for mode, opts in views:
                merged = {**opts, **extra}
                context = browser.new_context(**merged)
                attached: set[int] = set()

                def attach_once(pg: Page, m: str = mode) -> None:
                    if id(pg) not in attached:
                        attached.add(id(pg))
                        _attach_error_listeners(pg, m, errors)

                context.on("page", attach_once)
                page = context.new_page()
                attach_once(page)
                step = 0

                def shot(name: str, *, full: bool = full_page) -> Path:
                    nonlocal step
                    step += 1
                    path = out_dir / f"{mode}-{step:02d}-{_slug(name)}.png"
                    page.screenshot(path=str(path), full_page=full)
                    shots.append(str(path))
                    return path

                try:
                    walk(page, shot, mode)
                finally:
                    context.close()
        finally:
            browser.close()

    result = {"out": str(out_dir), "shots": shots, "errors": errors}
    print(json.dumps(result, indent=2))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Smoke-capture one URL in desktop and touch-phone views.")
    parser.add_argument("--url", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--phone-scheme", default="dark", choices=["dark", "light", "none"])
    parser.add_argument("--handover", action="store_true", help="Use 2x device scale factor for user handover")
    parser.add_argument("--full-page", action="store_true")
    args = parser.parse_args()

    scheme = None if args.phone_scheme == "none" else args.phone_scheme

    def walk(page: Page, shot: Callable[..., Path], _mode: str) -> None:
        page.goto(args.url, wait_until="networkidle")
        shot("page")

    result = verify_views(walk, args.out, phone_scheme=scheme, handover=args.handover, full_page=args.full_page)
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
