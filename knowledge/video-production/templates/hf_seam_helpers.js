/* Video Production OS — seam helpers for HyperFrames / GSAP compositions.
 *
 * Why this file exists: the seam-timing bug repeated three times (L-002 -> L-007 -> L-029),
 * so by LEARNING_LOOP clause 9 it is no longer hand-written. Copy this block into the
 * composition <script> (HyperFrames inlines scripts; no imports) and call makeSeams(tl, fps).
 *
 * Contract (measured in Cantuccio v05: 6 seams, speed ratio 1.00-1.03, 0 empty frames):
 *  - cut-the-curve: partial travel (default 230 px), exit power4.in / entry power4.out, same duration.
 *  - the entry POSITION starts one frame before the cut (L-007) but the element is only VISIBLE
 *    from the cut frame: zero overlap, the cut is not a dissolve.
 *  - visibility changes sit half a frame before the cut (L-029): seek-rendering never lands on a set.
 *  - the exit keeps a faint residue on frame cut-1 and is switched off by ctcOutHard on the cut.
 *  - titles bind to the PICTURE span, captions to the SOUND span (L-024) - pass the right frames.
 * Verify every seam afterwards: scripts/motion_trace.py --cut <s> on the composite that used
 * setpts=N/(fps*TB) for base and overlay (L-030).
 */
function makeSeams(tl, fps, opts) {
  const o = Object.assign({ travel: 230, dur: 0.3, fade: 0.2, residue: 0.12, axis: "x" }, opts || {});
  const F1 = 1 / fps, T = (f) => f / fps;
  const prop = (v) => (o.axis === "y" ? { y: v } : { x: v });
  function ctcIn(el, cutFrame, dir) {          // dir: +1 enters from the right/bottom (current = LEFT/UP)
    const d = dir === undefined ? 1 : dir;
    tl.set(el, Object.assign({ opacity: 0 }, prop(d * o.travel)), T(cutFrame) - F1);
    tl.to(el, Object.assign({ duration: o.dur, ease: "power4.out" }, prop(0)), T(cutFrame) - F1);
    tl.set(el, { opacity: 0.35 }, T(cutFrame) - F1 / 2);
    tl.to(el, { opacity: 1, duration: o.dur / 2, ease: "none" }, T(cutFrame) - F1 / 2);
  }
  function ctcOut(el, cutFrame, dir) {         // dir: -1 leaves to the left/top (the default current)
    const d = dir === undefined ? -1 : dir;
    tl.to(el, Object.assign({ duration: o.dur, ease: "power4.in" }, prop(d * o.travel)), T(cutFrame) - o.dur);
    tl.to(el, { opacity: o.residue, duration: o.fade - F1 / 2, ease: "none" }, T(cutFrame) - o.fade);
    ctcOutHard(el, cutFrame);
  }
  function ctcOutHard(el, cutFrame) {
    tl.set(el, { opacity: 0 }, T(cutFrame) - F1 / 2);
  }
  function showOn(el, frame) {                 // hard cut-in of a static element, half-frame safe
    tl.set(el, { opacity: 1 }, T(frame) - F1 / 2);
  }
  function hideOn(el, frame) {
    tl.set(el, { opacity: 0 }, T(frame) - F1 / 2);
  }
  return { ctcIn, ctcOut, ctcOutHard, showOn, hideOn, T, F1 };
}
