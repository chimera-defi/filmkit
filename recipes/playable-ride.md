# Ride something that moves (a playable third-person or first-person course)

For a page where the viewer steers onto a moving subject (a whale's back, a train roof). "Keep it steady" and
"Keep the camera readable" come from reading a sibling prototype's course and lens code; `examples/whale_cloud/ride.js`
uses only the exponential camera smoothing and tall-screen FOV from them. "Make it playable" is what that file does.

## Keep it steady (advice from the prototype; `ride.js` neither slices time nor uses one course clock)
- Give the course one clock: time is the long axis, and steering only moves the rider sideways. Every pose is then a
  function of (time, x), so a demo pilot, a replay and a player share one code path.
- Step physics in fixed slices of 1/120 s or less, so a slow phone and a fast desktop fly the same line.
- Smooth speed, steering and camera with `k = -Math.expm1(-dt * rate)`, never a fixed per-frame factor.
- To follow a moving surface, solve for the surface point in world space each step and blend the sky path onto it
  with an eased weight that rises before contact and falls after it.

## Keep the camera readable
- Aim at where the rider will be (about 0.7 s ahead on the course), not where they are.
- Roll only a few degrees, applied after `lookAt` with world up; take bank and pitch from the path's derivative.
- Widen the field of view on a tall screen, or the subject is cropped.

## Make it playable by a person
A scripted pilot that reacts in one frame proves nothing. In the first ride here it landed every run, while pilots
reacting 0.3-0.5 s or more late landed 1 run in 24.
- Turn a well-timed press into a guided leap: a fixed arc onto the target, not a free jump the player must aim.
- Offer the jump only while there is a long ride left, not as the subject is about to leave.
- With hands off the controls, wait near where the subject will appear, so every pass is in reach.
- Show the instruction on screen while playing, and change it at the moment to act.
- Entering play mode must start the clock even from a paused or scrubbed page.
- Test with real key events through the page's own loop, a 0.5 s delay and no steering, including
  one who skips the first passes (`ride_check.js`, `people`).
- Check the renderer's quality settings from the play camera: a low camera can need more ray steps than the still views.
- Test left and right against screen axes, not against the sign the code used.
