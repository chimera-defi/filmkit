# ChatGPT Instant images in one cheap batch (`filmkit.gen.chatgpt`)

1. Free on the operator's plan, about 70 s an image; use it before paid gpt-image-2 (`filmkit.gen`).
2. Write a requests file: line 1 is the style header sent with every request, then `name: prompt` per line; add `[attach /abs/a.png ...]` to upload references (redraws, edits).
3. `python3 -m filmkit.gen.chatgpt req.txt --out art/in [--chat URL]` runs ONE `claude -p --chrome --model haiku --effort low` worker for the whole batch (`--dry` prints its brief).
4. Worker log: `<out>/chatgpt_worker.log`; inbox is `$CHATGPT_INBOX` (default: the Agent Host files inbox). The worker follows `~/.claude/skills/operator-chrome/chatgpt-images.md` with the selectors of `research/image-model-bench/code/chatgpt_images.js` (`SEL`): it reads the composer and counts new `img[alt^="Generated image"]` in the page instead of screenshots, stamps the time, sends, and asks once more for delivery when ChatGPT does not deliver. The PNG itself comes from the Agent Host inbox: the extension returns about 1k chars, so the blob fetch that script does over CDP cannot carry it here.
5. Composer rule: any text in the box it did not type stops the batch with `STOP composer: <exact text>`; it never clears a draft.
6. Output is only `name -> path, size, PASS|HAZE` (or `FAILED`), from `collect_sheet.py` on the Agent Host inbox PNG sent after that request.
7. Look at the images yourself, not page screenshots. Retry a HAZE or wrong image with a new line naming the fault, at most twice.
8. Your own context holds the requests file and the result lines only; the worker's screenshots stay in its process.
9. Tests: `python3 -m unittest tests.test_chatgpt` (parse, brief rules, inbox matching; no browser).
Set `CHATGPT_INBOX` to the directory where your host delivers the PNGs (on our Agent Host: the control-files inbox under the deploy dir); the tool exits with a message when it is unset.
