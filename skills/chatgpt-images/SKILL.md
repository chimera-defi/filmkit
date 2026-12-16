---
name: chatgpt-images
description: Use when a film needs many keyframes, plates, cut-out sprite sheets or redraws and a signed-in ChatGPT account (Instant images) is available in Chrome, so the images cost $0 on the plan instead of a paid image API; also when a ChatGPT image came back hazy, haloed or wrong and needs a retry.
license: MIT
compatibility: Claude Code with Claude in Chrome (`claude --chrome`), a Chrome signed in to ChatGPT, a file connector that delivers PNGs to a folder on your machine (CHATGPT_INBOX); Python 3.10+ with Pillow and numpy
---

# ChatGPT Instant images, in one cheap batch

**$0 on a ChatGPT plan, about 70 s an image.** Try it before paid gpt-image (`filmkit.gen`). One haiku worker drives the
whole batch in your signed-in Chrome; your own context holds only the requests file and one result line per image.

## Run it
1. Write a requests file. Line 1 is the style header sent with every request. Then one `name: prompt` per line.
   Add `[attach /abs/ref.png]` to give a reference (a redraw or an edit). `#` lines are comments.
2. Check the brief, free: `python3 -m filmkit.gen.chatgpt req.txt --out art/in --dry`
3. Run: `CHATGPT_INBOX=/where/pngs/land python3 -m filmkit.gen.chatgpt req.txt --out art/in [--chat URL] [--opaque]`
4. Each line back reads `name -> path, size, PASS|HAZE` (or `OPAQUE (alpha n/a)` with `--opaque`, or `FAILED: reason`).
5. Open every image yourself. A result line is not a look.

Full setup (browsers, outbox for references, every variable): `recipes/chatgpt-images.md`. Connecting Chrome and the rules
for driving it: `docs/CHROME.md`.
The collector `filmkit/gen/collect.py` is the default `CHATGPT_COLLECT`; it copies a delivered PNG and grades its alpha.

## Wording that works
- **Cut-out sheet prefix:** "Next sheet, same <style> and light from the upper left as sheet <ref>. One image, 1536x1024
  PNG. Fully transparent background with hard clean edges: no haze, no glow, no cast shadows, no ground. Six objects
  well apart, in two rows:" then the objects.
- **Suffix:** "No text, no logos, no people."
- **Redraw:** "Sheet N, a redraw of the X sheet, because <fault>. Same style ..."
- **Pose:** "the same X, same size and angle, head turned the other way".
- **Ink style:** "loose, confident fountain-pen line drawing like a travel sketchbook page: black ink line only,
  varied line weight, a few hatching strokes, some lines left open, no colour, no fills, no grey wash, no paper".

## Check
- PASS means a clean cut-out: clear > 0.4 and half < 0.03. Preview on dark green to see halos:
  `python3 -m filmkit.gen.collect --src x.png --name x.png --out art/in --preview /tmp/x.jpg --bg 30,70,40`
- Opaque plates and keyframes always read HAZE. Pass `--opaque` or judge them by eye.
- Ink lines antialias (half 0.08-0.14). Judge ink by eye.
- Look for: the right objects, well apart, no text, logos or people, no baked shadow or halo.

## Retry rule
Hazy, haloed, lettered or wrong: ask once more in the same chat, naming the fault ("the same sheet with a fully
transparent background, hard clean edges, no haze"). At most 2 retries per image, then move on and report it.

## Safety
- Never type credentials. A login page, CAPTCHA or usage-limit notice stops the batch with the exact text.
- Text in the composer you did not type stops the batch (`STOP composer: ...`). Never clear someone's draft.
- Each new-chat batch leaves a chat (the worker prints `CHAT <url>`) and delivered copies in the inbox. Delete what you
  made when done, or reuse the chat with `--chat URL`. Close every tab you opened.

## What we saw
- First drafts: about 2 in 10 cut-out sheets came back hazy and 1 more had a halo; the named-fault retry fixed them.
- A tuned prefix: six sheets in a row PASS first try (clear 0.44-0.58, half 0.008-0.022), 80-90 s each.
- Long batches can time out but still send: check the inbox before re-sending. The inbox file is the proof.
