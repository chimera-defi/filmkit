# ChatGPT Instant images in one cheap batch (`filmkit.gen.chatgpt`)

1. Free on a ChatGPT plan, about 70 s an image; use it before paid gpt-image-2 (`filmkit.gen`).
2. Write a requests file: line 1 is the style header sent with every request, then `name: prompt` per line; add `[attach /abs/a.png ...]` to upload references (redraws, edits).
3. `python3 -m filmkit.gen.chatgpt req.txt --out art/in [--chat URL]` runs ONE `claude -p --chrome --model haiku --effort low` worker for the whole batch (`--dry` prints its brief).
4. Worker log: `<out>/chatgpt_worker.log`. Host setup, all environment variables: `CHATGPT_INBOX` (the directory where ChatGPT's file connector delivers PNGs), `CHATGPT_COLLECT` (a script that copies one delivered PNG into `--out` and prints `name -> path, size, PASS|HAZE`), and optionally `CHATGPT_DELIVER` / `CHATGPT_REDELIVER` (the sentence that asks ChatGPT to deliver). The worker reads the composer and counts new `img[alt^="Generated image"]` in the page instead of taking screenshots, stamps the time, sends, and asks once more when ChatGPT does not deliver. The PNG comes from the inbox, because the browser extension returns only about 1k characters per call.
5. Composer rule: any text in the box it did not type stops the batch with `STOP composer: <exact text>`; it never clears a draft.
6. Output is only `name -> path, size, PASS|HAZE` (or `FAILED`), from `$CHATGPT_COLLECT` on the inbox PNG delivered after that request.
7. Look at the images yourself, not page screenshots. Retry a HAZE or wrong image with a new line naming the fault, at most twice.
8. Your own context holds the requests file and the result lines only; the worker's screenshots stay in its process.
9. Tests: `python3 -m unittest tests.test_chatgpt` (parse, brief rules, inbox matching; no browser).
