# Your signed-in Chrome as a route

Two routes use sites you are already signed in to, so they cost plan credits instead of an API bill:
- **ChatGPT Instant images:** keyframes, plates and cut-out sheets ([skill](../skills/chatgpt-images/SKILL.md), `filmkit.gen.chatgpt`).
- **Google Flow:** Veo clips ([skill](../skills/google-flow/SKILL.md), `filmkit.gen.flow`).

Both are **optional**. Films in code (`FK.*`, shaders, image and video APIs) need no browser at all. Use Chrome only when
a signed-in plan is the cheaper or the only way to get a picture or a clip.

The agent drives your real Chrome through **Claude in Chrome** (the `mcp__claude-in-chrome__*` tools), in new tabs beside
your own, with your sign-ins. That is why the rules below are strict.

## Connect
1. Install the Claude in Chrome extension in the Chrome that is signed in to ChatGPT or Flow. Chrome can be on another
   machine than the agent; the extension connects them.
2. Start the agent with `--chrome`:
   - interactive: `claude --chrome`;
   - one-off: `claude -p --chrome "..."`. The kit's workers do this for you. A headless one-off that reports
     "Claude in Chrome requires permission" can't answer the prompt: approve it once in the browser, or run the worker
     from an interactive `--chrome` session.
3. Check: `list_connected_browsers` lists your browser. Nothing listed means the extension is not connected; fix that
   rather than retrying.
4. Several browsers connected? Only one may be signed in. The workers try them in order and keep the first that shows
   the composer; pin one with `CHATGPT_BROWSER` or `FLOW_BROWSER` once you know its id.

## Rules (the workers keep them; keep them yourself when you drive Chrome by hand)
- **A login page means stop.** Report the exact text and wait for the person to sign in. Never type, read or save a
  password, a 2FA code or a token. Never click through a CAPTCHA, consent wall or usage-limit notice.
- **Never type over a draft.** Text in a composer that you did not type may be someone's unsent message. Don't select,
  clear or edit it: stop and report the exact text. ChatGPT can restore a saved draft several seconds after the page
  loads, so wait about 10 s and read the composer's text, not only a screenshot, before typing.
- **Post only what you were asked to post**, in the words of the person who owns the account.
- **One tab group per session.** Call `tabs_context_mcp` first; create a group only when there is none. Reuse one tab.
  Tab ids from another session are stale.
- **Close every tab you opened before your turn ends**: on success, on failure and on a stop. Then check with
  `tabs_context_mcp`. Never leave tabs for the person to close.
  A worker that times out is killed before it can close tabs or print `CHAT`/`PROJECT`: check the tab group and the
  account's recent chats or projects yourself after a timeout.
- **Clean up what you made.** A new ChatGPT chat or a new Flow project stays in the account. The workers print
  `CHAT <url>` and `PROJECT <url>` for each one they start: delete those when the batch is done, unless you were told
  to keep them. Reuse one with `--chat URL` or `--project URL` instead of starting more. Delete delivered copies you
  don't keep from `CHATGPT_INBOX` and `FLOW_INBOX` too.
- **Spend caps first.** Flow: one output per prompt (it can default to 2) and `--credit-cap N`. ChatGPT: watch for the
  usage-limit notice; it is a stop, not a retry.
- No signed-in site needed? Use a headless browser on your own machine instead of the person's Chrome.

## How the workers run
Each batch is ONE cheap worker (`claude -p --chrome --model haiku --effort low`). Your own context holds only the
requests file and one result line per image or clip; the worker's screenshots stay in its process.
1. Write a requests file: line 1 is the style header sent with every request, then `name: prompt` per line.
2. `--dry` prints the worker's brief for free. Read it once.
3. Run. Result lines: `name -> path, ...`, or `FAILED: reason`, plus any `BROWSER`, `CHAT`/`PROJECT`, `STOP` or `FAIL` lines.
4. Files come back through a folder, not through the browser (a tool call returns only about 1k characters):
   ChatGPT delivers PNGs through a file connector into `CHATGPT_INBOX`; Flow clips are Chrome downloads, synced into
   `FLOW_INBOX`. Each file is matched to its request by the time it was sent.
   A generic sample of that connector: `examples/mcp_inbox/README.md`.
5. Look at every image and clip yourself before it goes in a film.

Setup details and every variable: [recipes/chatgpt-images.md](../recipes/chatgpt-images.md) and
[recipes/google-flow.md](../recipes/google-flow.md).

## Driving Chrome by hand
For a one-off (a redraw in an existing chat, advice over several turns):
1. Load the tools in one `ToolSearch` call (`tabs_context_mcp`, `navigate`, `computer`, `find`, `get_page_text`,
   `browser_batch`, `tabs_create_mcp`, `tabs_close_mcp`).
2. `navigate`, wait, then a cheap screenshot (scale 0.5) or `get_page_text`. Click by a `ref` from `find`.
3. Group a reply's worth of actions in one `browser_batch` (flat `{"name": ..., "input": ...}` items, not nested).
4. Stamp the time (`date '+%F %T'`) before you send, so you can match the delivered file.
5. A batch that timed out may still have sent: check the page and the inbox before you send again.

## Errors you may see
| error | meaning |
|---|---|
| "Claude in Chrome requires permission." | A headless worker can't answer the prompt. Approve it in the browser or run from an interactive `--chrome` session. |
| `too_big ... "maximum": 10 ... "duration"` | `computer wait` takes at most 10 s; chain two waits. |
| "browser_batch sub-actions must be objects ..." | Each action is `{"name": "computer", "input": {...}}`, never nested. |
| `javascript_tool` result cut short | Returns stop near 1k characters. Read long text with `get_page_text`. |
| "Allow file materialization?" in ChatGPT | Only the account owner can click Allow; the request times out until they do. |
