---
name: film-reach
description: Use when storyboarding, cutting or posting a short film, animation or explainer meant for X (Twitter), when a posted video got few views or no engagement, when someone asks how to make a video "go viral" or get more reach on X, or when planning the post text or a test of a new video format there.
---

# Film reach on X

Most low-reach films are lost before anyone watches: frame 0 gives a scroller no reason to
stop, the shape is wrong for a phone, or the post goes to followers who came for something
else. This skill covers what to decide at the storyboard, what to check before upload, and how to
test a change so the result means something. Posting, tagging and replying from someone's
account always need that person's yes.

Status: v2 (2026-12-02), first read 2026-12-07: **LOW REACH, no rule shown to work yet.** The first test (the 4:5 recut,
three standalone posts at 17:00 UTC) got 99, 64 and 56 views at 48 h, median 64, against a locked baseline median of 237
and best of 815 (n = 3; format and hour changed together, so it cannot say which did nothing). All three stayed under 200,
which points at the account's reach and not at the films, as a hypothesis. Every rule below keeps its grade: this run
neither confirmed nor cleared them. The **grok** grade marks the rules that rest on Grok's advice alone. `evidence.md`
holds the dated sources and the test log. Revise after each read.

## Evidence grades
Each rule carries one. Keep it when you repeat the rule; the low grades go first if a test
disagrees.
- **code**: xai-org/x-algorithm, read with `gh api`.
- **X**: X's own accounts or staff posts, read first-hand.
- **observed**: our own posts, with n.
- **third-party**: blogs and secondary reports, including X staff posts we didn't read ourselves.
- **grok**: Grok's advice only (four CLI rounds plus the owner's Grok chat), not tested by us.
- **opinion**: an agent's judgement. **folklore**: repeated, with no source.

## At the storyboard (for the director): catchy by default
Use these for every film, not only ones headed to X: a film that holds a stranger on a phone holds everyone else too.
The numbers are working numbers, set from one re-cut that met them (a 157 s film cut to 73.9 s), not from results.
1. **Frame 0 is the poster, and the brand or title.** For a kit or tool film, frame 0 is the title sticker, whole and bright (tools_v2, 12-06: a mug opener, not the title, was called a regression). Otherwise open on the strongest picture: a character, the conflict, a big card. Any title is
   complete at frame 0, never typing on. No black, fade, blur or empty scene. X calls the thumbnail "the first thing
   people see". [X; observed: all three map-film posts opened on a near-blank map, none passed 815 views or 2 likes, n = 3 (2026-12-02 re-read)]
2. **Section changes get a beat.** In a film made of sections (tools, features, agents), leave 0.7-0.8 s between one section and the next, and give a section the viewer has not seen before (agents) about 1 s a sticker. Speed up inside a section, not across the change.
   Hook inside 3 s: motion plus a line. Something moves by 0.5 s, and a short caption (at most 6 words, high
   contrast, readable muted) is on screen from frame 0: the stake or the promise, not the setting. Name the thumbnail
   moment in the storyboard; a 1-2.5 s cold open on it is the easy way to do both. [code: dwell 0.05, not dwelled -0.02;
   X: text "at a glance"; the 3 s and 6 words are grok; the 0.5 s is opinion; the 1-2.5 s cold open is observed, the
   length our recuts used]
3. **Conflict early.** Who is against whom is clear by 3 s in a film under 30 s, and by 15 s in a longer one. The 157 s
   film reached its conflict at 51-58 s; the re-cut reached it at 13.9 s. [grok; the times are observed]
4. **Re-hook at 15-20 s** in anything over 40 s: a turn, a reveal or an escalation, not more setup. [grok]
5. **No dead holds.** No shot holds still for more than 2.5 s; keep something moving (a camera drift counts). Setup
   (before the conflict) is at most about 15 % of the runtime (re-cut: 11.4 of 73.9 s; the long film: 50 of 157 s).
   Captions read at most about 3 words a second. Map cards and typewriters finish inside 1 s. [grok; the ratios are
   observed]
6. **Big captions, read muted.** Burned in, with the font size at least 5 % of the frame width: 54 px at 1080 wide,
   96 px at 1920 wide, about 20 px when the frame is shown 390 wide. A 16:9 frame shown on a phone is smaller still, so
   scale up, not down. About 28 characters a line at 4:5 (40 at 16:9), two lines at most, dark on a light strip, whole,
   never typed. Keep the
   lowest text about 150 px above the bottom, clear of the player controls (unchecked against X's player).
   [X: on-screen text "at a glance"; the sizes are opinion]
7. **4:5 for X** (1080x1350). X says short video "plays best vertical", and the code's video carousel takes only frames
   taller than wide (off by default). 9:16 over 4:5 is untested. A 16:9 master is fine if its centre holds the action.
   [X + code; 4:5 is opinion]
8. **Length.** A main post is 45-75 s. Lore and extra jokes go to a reply or a second post; a 15-30 s teaser is
   optional. Asked for a set length, keep it. [grok; untested on our account] Over 140 s needs Premium.
   [third-party]
9. **Close short, then credit.** The last line is one short caption (about 7 words or fewer) over a quiet image, then a
   credits card of 3-5 s with the model credits. Don't cut the credits for X, and don't open on a disclaimer. No AI
   label is required for fictional cartoons as far as we could read (X's Help Center was not readable). [grok for the
   closer; the credits are the owner's rule]
10. **Each part of a series stands alone**, with its own hook, as a new post rather than a quote of part 1. The mixer
    collapses branches of one conversation (`DedupConversationFilter`). [code for the filter; opinion]

Grok advice we did not take: cutting the end credits (owner's rule), 9:16 over 4:5 (untested), and seeding replies from a
second account (inauthentic engagement; never).

## Before upload
- X copy: H.264 CRF 17, max 18 Mbps, AAC 256 kbps, tagged bt709 (untagged files read dark in green tones).
- Upload the file natively. A link to the site posts as a card that doesn't autoplay.
  [observed: link-card posts got 40 and 161 views, n = 2; that X shows the video rather than the card
  when both are present is third-party, cited by Grok]
- Run the catchy pass on the final file (the director's `HOST.md`): a contact sheet of the first 3 s at 390 wide, muted,
  scored against rules 1-9 above. Then check the cut out of the cold open and a few captions by eye.
- To recut an existing 16:9 film to 4:5, crop the centre of the master
  (`ffmpeg -i in.mp4 -vf "scale=-2:1350,crop=1080:1350" out.mp4`; the plates are made 16:9) and check that nothing
  important falls outside the crop. Put the cold-open frame first and burn captions in after the crop. [tool: none ships yet]

## The post
- **One line that states the joke or the claim, then a question.** Process talk ("made a
  small anim with Claude") gives a stranger no reason to watch. [opinion]
- **The site link can go in the post.** With a video attached, X shows the video. The
  published weights have no link penalty, only a small "open link" weight (0.2). `has_url`
  goes to a model whose use of it isn't published, so the effect is unknown. [code: no
  published penalty; placement is opinion]
- **Check who will see it first.** The small-author boost (`author_cold_start.rs`) only
  reorders posts already fetched for a viewer; whether cold retrieval reaches strangers is
  unknown. Out-of-network posts carry a discount below 1 (README). If the followers came
  for another topic, the first viewers may not be the film's audience: say so before judging
  the film. [code for the mechanics; the mismatch is opinion]
- **Tag only someone you credit.** Mentions have no weight in the code. A viewer's
  predicted mute (-58.8) and block (-31.2) are among the largest negatives, so tags that annoy
  can cost reach. [code for the weights; the effect of tagging is opinion]
- **A new account doesn't help.** It has no followers to start from. Don't delete and
  repost, cross-post from a second account, or buy engagement. [code + opinion]

## Testing a change
The answer is a test plan, not a list of tips:
1. **Baseline**, locked before the first post: the old posts' views, replies, reposts and
   likes, with dates, n and post type, plus average watch time if the owner shares
   analytics. Note anything that makes the baseline mixed (other languages, quote posts,
   link cards).
2. **One change, named and judged as a whole.** For example, "the 4:5 recut" (frame 0,
   shape, captions together). Keep the account, the hour and the post shape like the baseline.
   A still, a teaser clip, a new hour or a reply campaign each needs its own test.
   If the account owner changes a second thing anyway (their call), run it. Log both changes as
   confounded in the test log, judge only the bundle, and make the split the next test.
3. **Reads at 2 h and 48 h**: impressions, views per impression, average percent watched
   (not completion, which punishes longer films), replies, reposts, bookmarks, follows.
4. **A judge date and a rule written in advance**, with a floor above the baseline's best post
   (a descriptive bar, not a test of significance or cause) [opinion]. For example: "median at least 5x the baseline median, and above the
   baseline's best post, is consistent with the change having helped; with n = 3 it doesn't prove it."
5. Log the result in `evidence.md`, then revise this skill.
