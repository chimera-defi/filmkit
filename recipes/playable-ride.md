# Ride something that moves (a playable third-person or first-person course)

For a page where the viewer steers onto a moving subject (a whale's back, a train roof). Used in
`examples/whale_cloud/ride.js`; the steadiness rules come from reading a sibling prototype's course and lens code.

## Keep it steady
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
A scripted pilot that reacts in one frame proves nothing. In the first ride here it landed every run, while a pilot
half a second late almost never did.
- Turn a well-timed press into a guided leap: a fixed arc onto the target, not a free jump the player must aim.
- With hands off the controls, drift toward the subject, so chances keep coming.
- Show the instruction on screen while playing, and change it at the moment to act.
- Entering play mode must start the clock even from a paused or scrubbed page.
- Test with real key events through the page's own loop, a 0.5 s delay and no steering (`ride_check.js`, `people`).
- Test left and right against screen axes, not against the sign the code used.
