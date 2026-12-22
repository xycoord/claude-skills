#!/usr/bin/env python3
"""The council's sign-in card: a small MCP server the dev plugin starts.

`council_signin` starts `agy login --no-browser` and shows a card (MCP Apps,
signin_card.html) with the sign-in link and a box for Google's code. The code
goes from the card to agy's stdin and is never logged or returned. The login
process belongs to this server, because a code only works with the process
that made its link.

T3 Code and the Claude desktop app draw the card. Anywhere else the tool
returns the sign-in message as markdown instead, and Claude passes the code
the user pastes to `council_signin_submit`. Only Gemini is handled so far.
Written against agy 1.6.2 and MCP Apps 2026-01-26; standard library only.
"""

from __future__ import annotations

import atexit
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

sys.dont_write_bytecode = True  # keep __pycache__ out of the plugin folder
from format_signin import ANSI_RE, missing_oauth_params  # noqa: E402
from gemini_agent import agy_env, needs_sign_in, plan_sign_in  # noqa: E402

HERE = Path(__file__).resolve().parent
CARD_URI = "ui://council/signin.html"
CARD_MIME = "text/html;profile=mcp-app"
CARD_META = {"ui": {"prefersBorder": True}}
CARD_APPS = ("t3-code", "claude-desktop")  # CLAUDE_CODE_ENTRYPOINT values seen to draw it
URL_RE = re.compile(r"(https://accounts\.google\.com/o/oauth2/auth\S+)\s")
LINK_WAIT, CODE_WAIT = 20, 45
DATA_NOTE = ("one sentence saying that whether Google may use these conversations follows the Enable Telemetry "
             "setting on their Google account (`/config` in agy)")

TOOLS = [
    {
        "name": "council_signin",
        "title": "Show the council sign-in card",
        "description": "Start the council's Gemini sign-in and show the user a card with the link and a box "
                       "for the code. Clears a saved sign-in that Google has stopped accepting. Call it only when `agy` is installed but not signed in, then end your "
                       "turn as the result says. Pass as_text when the user can't see the card.",
        "inputSchema": {"type": "object", "properties": {"as_text": {
            "type": "boolean", "description": "Return the sign-in message as markdown to pass on."}}},
        "annotations": {"readOnlyHint": False, "destructiveHint": False, "openWorldHint": True},
        "_meta": {"ui": {"resourceUri": CARD_URI, "visibility": ["model", "app"]}},
    },
    {
        "name": "council_signin_submit",
        "title": "Finish the Gemini sign-in",
        "description": "Finish the Gemini sign-in with the code Google gave the user. The card calls this "
                       "itself: call it only when the user pastes the code into the chat.",
        "inputSchema": {"type": "object", "properties": {"code": {"type": "string"}}, "required": ["code"]},
        "annotations": {"readOnlyHint": False, "destructiveHint": False, "openWorldHint": True},
        "_meta": {"ui": {"visibility": ["model", "app"]}},
    },
    {
        "name": "council_signin_status",
        "title": "Check the council sign-ins",
        "description": "Used by the sign-in card to refresh itself.",
        "inputSchema": {"type": "object", "properties": {}},
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
        "_meta": {"ui": {"visibility": ["app"]}},
    },
]


class SignInError(Exception):
    """A failure worth showing to the user as it is written."""


class Gemini:
    """agy's sign-in, and the one login process that is waiting for a code."""

    def __init__(self) -> None:
        self.proc: subprocess.Popen | None = None
        self.output = ""
        self.url: str | None = None
        self.reader: threading.Thread | None = None
        self.folder: str | None = None
        self.problem: str | None = None  # why the state is `blocked`

    @staticmethod
    def agy() -> str | None:
        return shutil.which("agy") or shutil.which(str(Path.home() / ".local" / "bin" / "agy"))

    def ask(self, *args: str, timeout: int = 20) -> tuple[int, str]:
        """Run a quick agy command in an empty folder, since agy reads the one it starts in."""
        empty = tempfile.mkdtemp(prefix="council-signin-")
        try:
            done = subprocess.run([self.agy(), *args], cwd=empty, env=agy_env(), stdin=subprocess.DEVNULL,
                                  capture_output=True, text=True, timeout=timeout)
        finally:
            shutil.rmtree(empty, ignore_errors=True)
        return done.returncode, (done.stdout + done.stderr).strip()

    def state(self) -> str:
        """`missing`, `out`, `in`, or `blocked`: signed in, but not in a way the judge accepts."""
        self.problem = None
        if self.agy() is None:
            return "missing"
        try:
            code, said = self.ask("login", "--status")
        except (OSError, subprocess.TimeoutExpired) as error:
            raise SignInError("Couldn't check whether Gemini is signed in.") from error
        if code != 0:
            if "not signed in" in said.lower():
                return "out"
            raise SignInError(f"Couldn't check whether Gemini is signed in: {said[-300:] or f'agy exited {code}'}")
        self.problem = plan_sign_in(said)
        return "blocked" if self.problem else "in"

    def drop_refused(self) -> None:
        """Sign agy out of a saved sign-in that Google has stopped accepting.

        `--status` only reads the saved sign-in, so without this it would go
        on saying "signed in" while every judge fails.
        """
        try:
            if not needs_sign_in(self.ask("models", timeout=30)[1]):
                return
        except (OSError, subprocess.TimeoutExpired):
            return  # no answer isn't a refusal
        try:
            cleared = self.ask("logout")[0] == 0
        except (OSError, subprocess.TimeoutExpired):
            cleared = False
        if not cleared:
            raise SignInError("Google no longer accepts agy's saved sign-in, and it couldn't be cleared. "
                              "Run `agy logout`, then try again.")

    def waiting(self) -> bool:
        return self.url is not None and self.proc is not None and self.proc.poll() is None

    def view(self) -> dict:
        state = self.state()
        if state == "in":
            self.stop()
        return {"state": state, "url": self.url if state == "out" and self.waiting() else None,
                "problem": self.problem}

    def start(self) -> None:
        """Have a login process waiting for a code, reusing one that already is."""
        if self.waiting():
            return
        self.stop()
        if self.agy() is None:
            raise SignInError("agy isn't installed any more, so Gemini can't sign in.")
        self.folder = tempfile.mkdtemp(prefix="council-signin-")
        self.proc = subprocess.Popen([self.agy(), "login", "--no-browser"], cwd=self.folder,
                                     env=agy_env(), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT, text=True, errors="replace", bufsize=1)
        self.reader = threading.Thread(target=self._read, args=(self.proc,), daemon=True)
        self.reader.start()
        deadline = time.monotonic() + LINK_WAIT
        while time.monotonic() < deadline:
            match = URL_RE.search(self.output)
            if match:
                if missing_oauth_params(match.group(1)):
                    break
                self.url = match.group(1)
                return
            if self.proc.poll() is not None:
                break
            time.sleep(0.05)
        said = self.output.strip()[-300:]
        self.stop()
        raise SignInError(f"agy didn't give a usable sign-in link. {said}".strip())

    def _read(self, proc: subprocess.Popen) -> None:
        for line in proc.stdout:
            if proc is self.proc:
                self.output += ANSI_RE.sub("", line)

    def submit(self, code: str) -> None:
        code = code.strip()
        if not code or re.search(r"\s", code) or len(code) > 4096:
            raise SignInError("That doesn't look like Google's code. Copy it again and paste all of it.")
        if not self.waiting():
            state = self.state()
            if state == "in":
                return  # sent twice, or finished somewhere else
            if state == "blocked":
                raise SignInError(self.problem)
            self.start()
            raise SignInError("That link had expired. Sign in again with the new one.")
        proc, before = self.proc, len(self.output)
        try:
            proc.stdin.write(code + "\n")
            proc.stdin.close()
            proc.wait(timeout=CODE_WAIT)
            self.reader.join(timeout=2)
        except subprocess.TimeoutExpired:
            self.stop()
            self.start()
            raise SignInError("Google didn't answer in time. Sign in again with the new link.") from None
        except OSError:
            pass  # it ended first: the check below says how that went
        said = self.output[before:].replace(code, "").strip()
        self.stop()
        state = self.state()
        if state == "in":
            return
        if state == "blocked":
            raise SignInError(self.problem)
        self.start()  # agy gives up after one bad code, so that link is spent
        if "invalid_grant" in said:
            raise SignInError("Google didn't accept that code. Sign in again with the new link.")
        raise SignInError(f"The sign-in didn't finish. Try the new link. {said[-300:]}".strip())

    def stop(self) -> None:
        proc, self.proc, self.url, self.output = self.proc, None, None, ""
        if proc and proc.poll() is None:
            proc.kill()
            proc.wait()
        if self.folder:
            shutil.rmtree(self.folder, ignore_errors=True)
            self.folder = None


gemini = Gemini()
atexit.register(gemini.stop)
signal.signal(signal.SIGTERM, lambda *_: sys.exit())  # so atexit runs


def text(message: str, error: bool = False) -> dict:
    return {"content": [{"type": "text", "text": message}], **({"isError": True} if error else {})}


def data(value: dict) -> dict:
    return {"content": [{"type": "text", "text": json.dumps(value)}], "structuredContent": value}


def show(as_text: bool) -> dict:
    state = gemini.state()
    if state == "missing":
        return text("agy isn't installed. Install it as references/sign-in.md says, then call this again.", True)
    if state == "in":
        gemini.drop_refused()
        state = gemini.state()
    if state == "blocked":
        return text(gemini.problem, True)
    if state == "in":
        return text("Gemini is already signed in. Carry on.")
    gemini.start()
    if not as_text and os.environ.get("CLAUDE_CODE_ENTRYPOINT") in CARD_APPS:
        return text("The sign-in card is on the user's screen. End your turn now with one short sentence asking "
                    f"them to sign in with it, and {DATA_NOTE}. Don't repeat what the card shows. It sends a "
                    "message to this chat when they finish. If they can't see it, call this again with as_text.")
    block = subprocess.run([sys.executable, str(HERE / "format_signin.py"), "--gemini-url", gemini.url],
                           capture_output=True, text=True, check=True).stdout.strip()
    return text(f"End your turn with the block below, word for word, then {DATA_NOTE}. When the user pastes the "
                f"code, pass it to council_signin_submit.\n\n{block}")


def call_tool(name: str, args: dict) -> dict:
    try:
        if name == "council_signin":
            return show(bool(args.get("as_text")))
        if name == "council_signin_status":
            return data(gemini.view())
        if name == "council_signin_submit":
            gemini.submit(str(args.get("code", "")))
            return text("Gemini is signed in.")
    except SignInError as error:
        return text(str(error), True)
    raise LookupError(f"no tool named {name}")


def handle(method: str, params: dict) -> dict:
    if method == "initialize":
        return {"protocolVersion": params.get("protocolVersion", "2025-06-18"),
                "capabilities": {"tools": {}, "resources": {}},
                "serverInfo": {"name": "council", "title": "Council", "version": "1.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": TOOLS}
    if method == "tools/call":
        return call_tool(params.get("name", ""), params.get("arguments") or {})
    if method == "resources/list":
        return {"resources": [{"uri": CARD_URI, "name": "Council sign-in", "mimeType": CARD_MIME, "_meta": CARD_META}]}
    if method == "resources/templates/list":
        return {"resourceTemplates": []}
    if method == "resources/read" and params.get("uri") == CARD_URI:
        return {"contents": [{"uri": CARD_URI, "mimeType": CARD_MIME, "_meta": CARD_META,
                              "text": (HERE / "signin_card.html").read_text(encoding="utf-8")}]}
    raise LookupError(f"unknown request {method}")


def main() -> None:
    for line in sys.stdin:
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(message, dict) or "id" not in message or "method" not in message:
            continue  # a notification, or not a request
        reply = {"jsonrpc": "2.0", "id": message["id"]}
        try:
            reply["result"] = handle(message["method"], message.get("params") or {})
        except LookupError as error:
            reply["error"] = {"code": -32601, "message": str(error)}
        except Exception as error:  # one bad request mustn't end the session's server
            reply["error"] = {"code": -32603, "message": f"{type(error).__name__}: {error}"}
        print(json.dumps(reply), flush=True)


if __name__ == "__main__":
    main()
