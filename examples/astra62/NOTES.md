# The Spirit Train

A 45-second, 13-shot animated short about a ticket making a round trip. All scenery, characters, props and movement were drawn in FilmKit Canvas with film-local JavaScript. The stereo score and effects were synthesized from scratch. Generation spend was $0.

## The cut

| Shot | Time | What happens |
|---|---|---|
| 1 · Reed | 0.0–3.4 | A beetle clings to a wind-bent seed head. The camera pulls back, and focus passes from the awns to the red-and-cream train on the viaduct. |
| 2 · Ride | 3.4–7.2 | The girl approaches from the left, pedals through the foreground and recedes up a curved path. Her feet follow the crank, and the scarf lifts behind her. |
| 3 · Ticket | 7.2–10.4 | A route diagram creases between her fingers. The corners fold, a white crane takes shape and lifts away. Focus shifts to the train disappearing into the wooded portal. |
| 4 · Tunnel | 10.4–13.8 | Two coupled cars approach along rails projected toward the far mouth. The vault, sleepers, wheel line and train use the same vanishing point. Two lamps emerge from the dark. |
| 5 · Boy | 13.8–17.0 | The white crane banks toward the boy and settles on his palm. The red cap has a dark band, brass button and wing badge. The grey tabby sleeps beside the spare navy cap. |
| 6 · Stamp | 17.0–20.2 | A turned wooden stamp descends onto the folded wing. On contact the paper turns blue. A cream wing seal becomes visible as the stamp rises and the crane refolds. |
| 7 · Departure | 20.2–22.0 | The blue crane starts on the sill to the boy's left, rises across his extended arm and passes out of view behind the open window's right jamb. |
| 8 · Lake | 22.0–25.4 | The train crosses beneath the overhead wire. Doves leave the parapet and two splashes disturb the water. Near leaves and flowers move faster across the frame than the distant town. |
| 9 · Window | 25.4–29.6 | A timber window frames the cyclist and running wolf. The camera follows them along the paved waterfront past shutters, awnings and lamps. |
| 10 · Bell | 29.6–34.6 | Her thumb works the brass bell. The wolf runs up from behind, closes its mouth on the yellow scarf and briefly holds the tail steady. |
| 11 · Lick | 34.6–37.0 | The girl turns to face the wolf. The wolf licks her cheek and squints. Their profiles dissolve into the rose-and-violet lake. |
| 12 · Return | 37.0–40.0 | The boy's smile falls. The blue crane lands on his palm at 38.2 seconds. His smile comes back as the sleeping cat breathes beside him. |
| 13 · Dusk | 40.0–45.0 | The lit train crosses above three splashes. Doves climb into the evening sky. The blue crane descends to the girl's hand at the handlebars, the wolf keeps pace and a distant bell rings. |

## Picture checks

The timeline validator found 13 contiguous shots. All 13 starting frames are keyframes in the assembled picture. Comparing all 1,337 adjacent in-shot frame pairs at 192 × 108 yielded zero identical pairs. The initial moving storyboard contained all 1,350 frames at 480 × 270. Review included shot stills, a palm crop, contact sheets through the fold and stamp, and a close sequence around the lick. Revisions connected the boy's hand and the wolf's neck to their bodies, grounded the village and tunnel in the landscape, and enlarged the wolf's head.

| Check | Measurement |
|---|---|
| Rider approach | At 3.40 s the girl measured 109 px tall, 10.09% of frame height. Near the foreground at 5.92 s she measured 440 px, 40.74%. |
| Street and dusk riders | 270 px at 27.62 s and 134 px at 44.15 s. |
| Wolf proportion | The side-by-side character models measured 181.3 and 83.0 px from top to bottom at unit scale, giving a wolf-to-girl head ratio of 2.185. The girl's measurement includes the short neck in her head drawing. |
| Blue bird departure | The anchor started 455.5 px from the palm pad. The closest opaque crane pixel was 346.0 px away. |
| Dusk landing | Frame 1,146, zero-based, is 38.200 s. The crane was still approaching on frame 1,145. From frame 1,146 its contact point follows the hand's breathing motion. |
| Sleeping tabby | With camera motion held constant, the back rose and fell through 11, 16, 12 and 11 px in boy, stamp, departure and duskboy. Every frame of each shot was sampled. |
| Dusk splashes | Starts at 41.2, 42.4 and 43.6 s. At 0.7 s after each start, the stroked outer ring measured 163 px across, an 81.5 px radius. |
| Focus and colour | The opening background blur goes from 15 to 0 px over 1.29–1.79 s as the near reed softens to 6 px. The ticket background goes from 19 to 0 px over 9.14–9.60 s. The lick is the only shot with a day-to-dusk dissolve. |
| Paper continuity | The crane is white on the frame before the stamp lands at 18.4 s. The contact frame shows blue, and the post-stamp shots use the same blue-and-cream drawing. |

Rider pixel counts use opaque hair and shoe colours in isolated renders of the production drawings. The bicycle is excluded. Ring and head measurements use alpha bounds. These checks and the sample coordinates are in [geometry.json](review/geometry.json).

## Sound

The 6/8 score passes a short melody between flute and felt keys over plucked strings, bass and a quiet bowed part. It thins during the stamp sequence. The foley includes a train whistle and wheel joints, paper folds and landings, the stamp, wingbeats, water impacts, the bicycle bell, the wolf's scarf catch and the lick.

The timeline schedules 18 effects against picture. The opening whistle accompanies the focus pull, and the wheel noise begins on the tunnel cut. The discrete gestures and water impacts use named cues. The first 1%-of-peak crossing of an isolated effect was at most 3.0 ms after its scheduled cue. A moving effect that starts between successive sampled poses can first appear on the next 30 fps frame, 33.3 ms later. The source stereo mix measured −16.0 LUFS integrated, with a −1.5 dBTP true peak. Per-effect measurements are in [sound-cues.json](review/sound-cues.json).

## Known limitations

The repeated arches reveal their procedural spacing in the wide shots. The train-window texture softens during the last part of the tunnel approach. At contact-sheet scale the beetle's legs and the crane's seal are small. The stamp close-up gives the clearest view of the seal. The ticket-to-crane fold includes a brief blend between the creased card and the articulated wing.

## Rebuild

From this folder, run these commands in order.

```bash
bash render.sh
bash audio/make.sh
bash finish.sh
```

The render stores verified shot chunks under the film's cache directory. The finish uses FilmKit's bloom, grain, vignette and AAC mux with a light saturation and contrast adjustment. The delivery sheet is sampled from the finished MP4 at frames 0, 60, 120 and every 60 frames thereafter through 1,320. The 1.8-second departure falls between the 20 s and 22 s samples. It appears in the action review sheet (not shipped).
