# Council sign-in

Check only the active judges listed in `SKILL.md` before messaging the user so they can handle any needed sign-ins in one go.

## Formatting the sign-in message

Always generate the message with `scripts/format_signin.py` and send its stdout **verbatim** as its own message straight away. Never fold it into a progress update, never rewrite it into prose, and never build the markdown by hand.

```bash
# Gemini only (extracts the OAuth URL directly from tmux with joined wrapped lines):
tmux capture-pane -p -J -t council-agy | python3 <this skill>/scripts/format_signin.py --gemini-pane -

# Codex only (or combine with --gemini-pane / --gemini-url when both need sign-in):
python3 <this skill>/scripts/format_signin.py --codex-url "<url>" --codex-code "<code>"
```

## Gemini (`agy`) setup and sign-in

1. Check for `agy` on `PATH` or at `~/.local/bin/agy`. If missing, install it with `curl -fsSL https://antigravity.google/cli/install.sh | bash`.
2. Run `agy models` in an empty folder. A list of models means it is signed in.
3. Otherwise, start `agy` in a detached tmux session named `council-agy` in an empty folder, 200 columns wide (`tmux new-session -d -s council-agy -x 200 -y 50 -c <empty-dir> agy`).
4. Press Enter on `"Google OAuth"`, then pipe `tmux capture-pane -p -J -t council-agy` into `scripts/format_signin.py --gemini-pane -` (`-J` joins wrapped lines automatically).
5. Send the script's output verbatim and wait for the user's code (or continue non-blocked work).
6. When the user pastes the code back, send it to the pane with `tmux send-keys -l -t council-agy "<code>"` followed by Enter.
7. Complete onboarding: accept the colour scheme, **untick** `"help improve Antigravity CLI"` on the terms page (it starts ticked and shares interactions with Google) unless the user said otherwise, and choose Done.
8. Kill the tmux session when the folder-trust prompt appears, then confirm `agy models` lists models.
9. If the user left without sending the code, skip the Gemini judge and note it beside the result.

## Codex setup and sign-in

1. Once per session, before any judge starts, update Codex: `npm install -g @openai/codex@latest`. Never run this while a Codex judge is running.
2. Check `codex login status`. If it shows a ChatGPT subscription login, Codex is ready.
3. Otherwise, start `codex login --device-auth` in the background (see `scripts/codex_agent.py` docstring for details) and read its output for the link and code.
4. Format the message with `scripts/format_signin.py --codex-url "<url>" --codex-code "<code>"` (combining with Gemini options if both need sign-in) and send its output verbatim.
5. Keep working while the user approves it, then re-check `codex login status` before launching the first judgement.
6. The device code lasts about 15 minutes. If it expires while the user is still around, start a fresh sign-in the same way. If they left without approving, skip the GPT judge and note it beside the result.
