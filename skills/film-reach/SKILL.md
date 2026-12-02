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

Status: v1, unmeasured. Built from X's published ranking code, X's own posts, Grok second
opinions and one account's posts (five, all weak, so they show what failed together, not which
part caused it). Revise after the first measured test. `evidence.md` holds the dated sources
and the test log.

## Evidence grades
Each rule carries one. Keep it when you repeat the rule; the low grades go first if a test
disagrees.
- **code**: xai-org/x-algorithm, read with `gh api`.
- **X**: X's own accounts or staff posts, read first-hand.
- **observed**: our own posts, with n.
- **third-party**: blogs and secondary reports, including X staff posts we didn't read ourselves.
- **opinion**: Grok or an agent's judgement. **folklore**: repeated, with no source.

## At the storyboard (for the director)
1. **Frame 0 is the poster.** Open on the strongest picture: a character, a conflict, a
   big card, with any title already complete. An empty map, a title typing on, black or a fade
   gives a scroller nothing. X calls the thumbnail "the first thing people see". [X; observed:
   all three of our map-film posts opened on a near-blank map, and none passed 754 views or 1 like, n = 3]
2. **The first seconds say who is against whom.** The model scores each viewer's predicted
   dwell and has a small negative weight for "not dwelled" (-0.02). The code gives no
   threshold in seconds, so "2 s" is a working rule. [code for the weights; opinion for the timing]
3. **Compose for a frame taller than wide.** We upload 4:5 (1080x1350): X says short video
   "plays best vertical", and the code's video carousel takes only frames taller than wide
   (it is off by default). Whether 9:16 beats 4:5 is untested. A 16:9 master is fine if its
   centre holds the action, but the upload is 4:5. [X + code; the 4:5 choice is opinion]
4. **Captions are read with the sound off.** Burn them in, large (about 54 px on a
   1080-wide frame, about 28 characters a line) on a plain strip. [X: on-screen text works "at
   a glance"; the size is our untested working number]
5. **Length is chosen per film.** 30–60 s for a first post is the usual advice. Over 140 s
   needs Premium. A long film needs retention data before you assume it holds people.
   [third-party + opinion]
6. **Each part of a series stands alone**, with its own hook, as a new post rather than a
   quote of part 1. The mixer collapses branches of one conversation
   (`DedupConversationFilter`). Whether quoting hurts is untested. [code for the filter; opinion]
7. **Credits and disclosures stay where the film has them, usually at the end.** Don't open
   on a disclaimer. We found no X rule requiring an AI label on cartoons, but we could not read
   X's Help Center, so treat label rules as unverified. [X, partial]
8. **Name the thumbnail moment in the storyboard**: the one frame that would stop a
   stranger. It becomes frame 0 (a 1–1.5 s cold open) and the poster. [opinion]

## Before upload
- Upload the file natively. A link to the site posts as a card that doesn't autoplay.
  [observed: link-card posts got 40 and 161 views, n = 2; that X shows the video rather than the card
  when both are present is third-party, cited by Grok]
- Check frame 0, the cut out of the cold open and a few captions by eye, on the final file.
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
