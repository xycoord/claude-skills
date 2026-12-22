# Council sign-in

Check only the active judges listed in `SKILL.md` before messaging the user so they can handle any needed sign-ins in one go. Start anything that can run in the background first, then end your turn with the sign-in and pick the rest up when the user is back.

## Gemini (`agy`)

1. Check for `agy` on `PATH` or at `~/.local/bin/agy`. If missing, install it with `curl -fsSL https://antigravity.google/cli/install.sh | bash`. The installer adds a `PATH` line to the user's shell files, so mention that when you install it on their own machine.
2. Run `agy models` in an empty folder. A list of models means it is signed in.
3. Otherwise call the `council_signin` tool (from this plugin's `council` MCP server; load it with ToolSearch if it is deferred). It starts the sign-in and says how to end your turn:
   - **T3 Code and the Claude desktop app** show a card with the link and a box for the code. End your turn as the result says. The card finishes the sign-in and sends "I've signed in to Gemini for the council."
   - **Anywhere else**, or with `as_text` when the user can't see the card, it returns a markdown block. End your turn with that block word for word, and pass the code the user pastes to `council_signin_submit`.
4. When the user is back, confirm `agy models` lists models before launching the judge.
5. If the user left without signing in, skip the Gemini judge and note it beside the result.

The link only works while the session that made it is open. If it has expired, the card offers a new one; without the card, call `council_signin` again.

Whether Google may use these conversations to improve its products is a setting on the user's Google account (`Enable Telemetry` in agy's `/config`), and this sign-in doesn't ask about it. Say so when you hand the sign-in over, as the tool result asks.

If the `council_signin` tool isn't available, run the sign-in by hand. Use the folder's full path every time, because the code arrives in a later turn, when the shell may be back in the user's project:

```bash
d=$(mktemp -d); echo "$d"; cd "$d"; mkfifo code
(sleep 1800 > code & agy login --no-browser < code > login.txt 2>&1 &)
sleep 3; python3 <this skill>/scripts/format_signin.py --gemini-pane login.txt
# when the user pastes the code (<d> is the path printed above):
cd "<d>" && python3 -c 'import os, sys; os.write(os.open("code", os.O_WRONLY | os.O_NONBLOCK), sys.argv[1].encode() + b"\n")' "<code>" || echo "The link expired: start again."
sleep 5; agy login --status
```

## Codex

1. Once per session, before any judge starts, update Codex: `npm install -g @openai/codex@latest`. Never run this while a Codex judge is running.
2. Check `codex login status`. If it shows a ChatGPT subscription login, Codex is ready.
3. Otherwise, start `codex login --device-auth` in the background (see `scripts/codex_agent.py` docstring for details) and read its output for the link and code.
4. Make the message with `scripts/format_signin.py --codex-url "<url>" --codex-code "<code>"` and hand it over as described below.
5. Once the user says they have approved it (or while you work, if you sent it mid-turn), re-check `codex login status` before launching the first judgement.
6. The device code lasts about 15 minutes. If it expires while the user is still around, start a fresh sign-in the same way. If they left without approving, skip the GPT judge and note it beside the result.

## Handing over a sign-in message

This applies to every sign-in without a card. Always generate the message with `scripts/format_signin.py` (or take it from `council_signin`), never by hand. If the script exits 2, fix what it reports; never send a link it refused.

**End your turn with the block, word for word, as your final message.** Apps can replace text written before a tool call with a short summary, which drops the link, so the user sees "open the sign-in link" with no link. This holds even when there is other work to do. The exception is a tool that shows the user a message exactly as written mid-turn (such as T3 Code's `send_to_user`): send the block with that and carry on.

The user can't open links in tool output or in an earlier mid-turn message. If they ask for the link, or you mention a sign-in that is still waiting, give the whole block again.
