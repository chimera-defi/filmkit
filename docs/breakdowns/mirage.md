# Mirage: a 5-minute short made with an agent running the video model

A dark 21:9 wizard-crime short, 5:18, made in 15 days with Seedance video on Higgsfield, with Claude Code running the
generations. "Wizard", the running time, the spend and the gold cuff come from the thread; the rest is in both. Read from [PJ Ace's thread](https://x.com/PJaccetturo/status/2134308495185121597) and the published
method file [MIRAGE.md](https://gist.github.com/theatlas-hub/7dfc0edc36405b846cd354634ed803a8). The figures below are the
authors'. We have not reproduced any of them.

## The numbers
- 765 jobs from the command line: 435 Seedance videos, 265 Seedream 5.5 images.
- 376 drafts at 480p, 47 shots printed in 4K.
- 7.4 references per take on average, 17 at most. Prompts averaged 8,853 characters.
- The producer puts the spend at more than $19.5k.

## The walk-through
1. **Who does what.** The director owns script, look, notes and every pick. The agent writes prompts, builds reference
   sheets, runs, checks, files and logs. After a note it runs the next version without asking.
2. **References.** Every character in the shot gets their own sheet, plus the props that matter, plus one location
   reference. Nobody who is not in the shot: an extra face sheet put that face on another character.
3. **The prompt** is one block in a fixed order: what each reference is for, who speaks and when, two or three lines of
   story, the technical rules (light, camera, screen direction), the cuts with seconds, then sound.
4. **One take first.** A changed prompt gets a single take. Batches come after the director says it works.
5. **Cheap draft, expensive print.** Draft at 480p, print only a picked draft in 4K, and set high bitrate on both
   (their CLI defaulted to standard and printed soft).
6. **Direction is written every time.** "He is always on the left" goes into every cut, or the model turns people round.
7. **Read what actually ran.** A script that split prompts dropped the sound design from four versions.
8. **Name the odd details.** A deliberate gold cuff (thread, note 8) kept being "fixed" until every session was told it was meant.
9. **Checking.** The agent pulls frames and rejects wrong faces, wrong facing, missing lines and unwanted music. Sound,
   acting and timing are judged by the director.
10. **Restyles and blocking.** A finished stretch can be re-styled in chunks (the output came back about 7 frames
    short, so give handles). Hard scenes are blocked in Blender with coloured stand-ins and fed in as a video reference.

## What we took
The working rules are in [recipes/video-model-film.md](../../recipes/video-model-film.md#shots-with-several-references).
Higgsfield's flags and limits (high bitrate, draft-to-4K by job id, up to 50 references) are its own and are untested on
the routes we use.
