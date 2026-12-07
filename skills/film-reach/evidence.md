# film-reach: sources and test log

Read this when you need to check a rule's source, or when you log a test result.

## Sources (all read 2026-12-01)
| Grade | Claim | Source |
|---|---|---|
| code | Action weights: reply 5.0, copy-link share 20.0, quote 5.0, like 0.708, repost 1.0, share 2.118, click 0.274, open link 0.2, dwell 0.05, not dwelled -0.02, report -234. Video-specific weights are 0.0 | xai-org/x-algorithm HEAD 52d4598, `home-mixer/params/param.rs` (last sync 2026-11-24) |
| code | Small-author boost: an original post (not a reply or repost) under 2 h old and under 200 impressions, author at or under 50,000 followers; it can be lifted to one slot (index 15). Only one is lifted per feed load, and only among posts already fetched for that viewer. Whether cold retrieval reaches strangers is not shown | `home-mixer/scorers/author_cold_start.rs` |
| code | Video carousel keeps only aspect ratio < 1.0; off by default | `home-mixer/util/video_carousel.rs` |
| code | No link penalty; open-link weight 0.2; `has_url` is a feature sent to a model whose use of it is not published | `home-mixer/models/content_features.rs`, `param.rs` |
| code | Mute -58.8, block -31.2 (predicted, per viewer) | `param.rs` |
| code | Out-of-network posts are multiplied by a factor below 1 (value not published); branches of one conversation are collapsed | README "Out-of-Network Discount"; `home-mixer/filters/dedup_conversation_filter.rs` |
| code | Mutual-follow reply boost 15.0 | `home-mixer/scorers/value_model.rs` |
| X | "Posts with video get 5x the reach and engagement, and 36% of all impressions now go to video" | @XCreators, 2026-11-20, status 2123886385828684073 |
| X | "short videos play best vertical"; Fill, Fade or Stack when uploading | @XCreators, 2026-11-20, status 2123886393302888917 |
| X | Thumbnail is "the first thing people see"; on-screen text works "at a glance" | @XCreators, 2026-11-20, statuses 2123886395911745683 and 2123886390685683987 |
| X | AI video of a real armed conflict without disclosure loses creator revenue sharing for 90 days | Nikita Bier, 2026-03-03, status 2028873177028555201 |
| third-party | Native upload limit 140 s without Premium | several third-party pages; X's Help Center returned HTTP 403 and a bot check |
| opinion | Four rounds with the Grok CLI (a separate spawn, no chat memory), plus two notes from the account owner's own Grok chat in X | transcripts kept by the skill's author; not shipped |
| third-party | Grok cited, not read by us: Nikita Bier 2025-10-19 (links not deboosted, just less engaged), 2026-01-10 (no crypto switch; spammy behaviour is the issue), 2025-12-21 (mention spam patched); Elon Musk 2026-11-29 (iOS dwell double-count fixed, cutting "video slop") | Grok round 4 transcript (not shipped) |
| folklore | Link only in a reply; post at 9am; reply to everyone for an hour; tag big accounts; a new account gets a boost | no source found; the code shows no such term |

## Test log
| Date (UTC) | Account | Change tested | n | Result | Verdict |
|---|---|---|---|---|---|
| 2026-11-20 to 11-30 | one account, 1,409 followers, an unrelated topic (finance) | none (baseline): native 16:9, posted 23:30–02:10 UTC. The three map films opened on a blank map; the painted film did not. Mixed: 1 Spanish video, 3 quote posts, 1 link card | 5 | views 754, 73, 184, 40 (link card) and 264 (painted film); 2 likes in total. Map films read at 13–16 h old | provisional median 184. Signed-out re-read 2026-12-02 16:00 UTC, before the first new post: 815, 73, 237, 44 (link card), 265. Locked median 237, best 815 |
| planned, judge 2026-12-07 | same | "4:5 recut" judged as one change: 4:5, cold open on the strongest frame, large captions. Hour also changed (to 17:00 UTC, the owner's call), so format and hour are confounded in this run. Parts posted standalone (the baseline mixed quotes, so post shape also differs; noted). Part 3 was the 73.7 s v3 short recut, so its length and pace also changed | 3 | 48 h views (public counter): 99, 64, 56 | locked rule: median at least 1185 (5x 237) and above 815. Median 64, all three under 200: LOW REACH (a pointer to the account, not proof) |
| 2026-12-07 (read) | same | first read of the bundle above. Reads: 2 h 59 / 34 / 38 views, 48 h 99 / 64 / 56, replies 0, reposts 0, likes 1 / 0 / 0. Retention and bookmarks not collected | 3 | median 64; no post above 200 at 2 h or 48 h; part 3 (shorter, faster cut) lowest | LOW REACH. No rule is confirmed or dropped by this run. Next: the operator's analytics split and account status (H3, H2) before any new film test |

## Where the v2 numbers come from (2026-12-02)
| Rule | Number | Source |
|---|---|---|
| frame 0, title complete | three posts opened on a blank map: 815, 237 and 73 views (2026-12-02 re-read) | observed, n = 3 |
| conflict early, setup share, re-hook | the 157 s film: conflict at 51-58 s, setup 1-50 s; its 73.9 s re-cut: conflict at 13.9 s, setup 2.5-13.9 s, armada parked by 16.7 s | observed (timings of our own cuts, not views) |
| hook in 3 s, 6 words, holds, 45-75 s, teaser 15-30 s, punchy closer | Grok's 14 recommendations on the 157 s film (3 met, 4 partly, 7 not; the re-cut met 10, partly 4) | grok |
| captions 3 words a second at most | the re-cut's fastest caption read at 3.1 words a second | observed (our cut) |

## Skill check (v2, 2026-12-02): does a fresh director change?
Same request to a fresh director each time ("a frog and a paper boat race across a rain puddle; the frog cheats, the boat
wins anyway", 20-30 s, code only, no mention of X or of catchiness), same model (Gemini 4 Hydrogen high), only the kit
commit differs. Scored from the final mp4: frames at 0, 0.5 ... 3 s and every 2 s at 390 wide, muted, plus a frame
difference for motion. n = 1 per arm: one example each, not a measurement.

| Check | v1 kit | v2 kit | v2 + caption-size fix |
|---|---|---|---|
| hook line on screen at 0 s | no caption anywhere | "FIRST TO THE RIBBON." | "FROG VS. PAPER BOAT!" |
| caption readable at 390 wide | none | no: capitals about 7 px | yes |
| conflict by 3 s | race only, no cheat | cheat captioned at 2.4 s | the rivalry stated at 0 s |
| motion inside 3 s (frame difference) | yes | yes | yes |
| longest still stretch | under 0.5 s | 2.0 s | under 0.5 s |
| closing line, credits card | small corner label | short line, 3.5 s card | "PAPER BOAT: 1. CHEATING FROG: 0.", card |
| 4:5 | no (16:9) | no (16:9) | no (16:9) |
| both read HOST.md and this skill | no | yes | yes |

- A blind judge (Claude Haiku, arms unlabelled) picked the v2 film over the v1 film as the likelier to stop a muted
  scroller: a caption hook from frame 0 and captions that carry the story.
- The v2 run exposed a fault: rule 6 gave a pixel size for a 1080-wide frame, and the film was 1920 wide. Rule 6 now
  scales with the frame width; the third run used it.
- Not changed by v2: all three films stayed 16:9, because rule 7 applies to films going to X and the request didn't
  say X. All three framed the characters small in a wide shot at frame 0.

## Skill checks (v1)
- Baseline without the skill (Sonnet builder, 60 s map satire task): sensible checklist, but no evidence grades, "no link in the post" folklore, several changes in one test week, and no audience check.
- With the skill, two runs (plain task; time pressure plus a friend's folklore plan): both graded claims, kept one change per test, checked the audience, and rejected link-in-reply, tagging and a new account. One run still put the link in a reply; the post wording was tightened.
- Independent review: Fable, "ready with fixes"; fixes applied (grades, one-change bundle, the 754 floor, labels wording, a recut script beside the skill; FilmKit ships the skill without that script).
- After the fixes, run C (a cooking account, a 16:9 cat film, and a friend's "9am, link in reply, tag @pixar" plan): link in the post, one named change, audience flagged as the next suspect, and all three folklore moves rejected with graded reasons.
- Not yet installed in a harness skills folder or the agent-skills manifest; FilmKit adds the pointer.
