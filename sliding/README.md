# Sliding lids → shelf: lock mechanism

Built on `3d_printing_combined_manufacture_sliding3.stp` (earlier: `…_sliding2.stp`, `…_sliding.stp`) (the suitcase upright, both lids slid 329 mm down
as legs). Viewer: `viewer/index.html` (animated). Drawings: `exports/PDF/sliding_lid_lock.pdf`,
`exports/DXF/` (one DXF per sheet + `sliding_lid_lock_all.dxf`). Models: `exports/STEP/`.

## How it works (per lid side, 4 per suitcase)
- **Track:** the body frame's 9.3 × 7 mm groove becomes a T-slot: 9.3 mm mouth 3.5 deep, 13.3 mm chamber to
  11.3 deep (an extrusion feature; frame web 2.8, side walls 2.3).
- **Runner** (POM, dovetail key into the lid rail): T-slider 55 mm long + strip, 369 mm in all (ends 2.6 mm above the front lid's new blocks). Hole A in
  the slider (shelf lock), hole B in the strip 329 mm lower (suitcase lock). Replaces the remaining rectangular runner strips and tabs
  near the lid tops (10 parts in sliding2).
- **Lock pin** (POM, Ø5, knob, moulded leaf spring; housing clipped to the frame's outer side face by two
  pegs): goes through a Ø5.4 hole in the frame wall into hole A or B. It rides on the runner (2.45 mm out on
  the strip, 4.45 on the slider; a 2.5 mm 45° ramp on the slider pushes it aside) and clicks in by itself.
  Pull stroke 4.85 mm.
- **Stop insert** (slot bottom, z −182.4…−160, resting on the frame's bottom bar, bonded) and **top plug** (slot
  top): end stops for the slider. The bottom bar has a strip-wide slot so the strip can hang through it in shelf mode.
- Suitcase → shelf: pull both knobs of a lid, the lid slides down by its weight, the pins click into A.
  Shelf → suitcase: unload, hold the body, pull the knobs, the body lowers, the pins click into B.

## Checked
- Runners over 0…329 mm (every 15 mm and both ends): clear of frame, stop, plug and housing; all 4 corners.
- Whole lids (incl. the foot hinges) vs the new parts: clear (the front lid rail rests flat on the frame face at
  the top of travel: a face contact, no overlap).
- Pins fully seated (no overlap) at both ends; pin clear of the frame and the housing engaged and pulled.
- Shelf mode: slider on its stop (0.0 gap). Suitcase mode: slider 0.3 under the top plug.
- Load (estimate, not tested): Ø5 POM pin in shear ≈ 590 N each, 240 kg for four.

## Pin centred in the frame (supersedes "Pin hole moved" below)
At u = 2.9 the Ø5.4 hole ran 0.2 mm from the frame's front edge, across the step of the slot's mouth, and broke
out of the housing's front edge. The pin now sits at u = 7.0, the middle of the 14 mm frame: its hole (u 4.3–9.7)
goes through the slot chamber's side wall (u 3.5–11.3), 0.8 mm clear of the mouth step and 1.6 mm of the
chamber's back. To carry the holes, the runner's T-head now fills the chamber's depth (u 3.7–11.1, was 7.0) and
the strip goes to u 10.3 (was 6.4); both holes keep ≥ 0.6 mm of wall all round. The housing is centred on the pin
(u 1–13), and so is the knob. The stop insert's peg and its frame hole are gone (the insert now rests on the bottom
bar). New check `src/check_runner_body.py`: the runners against every body part over the travel — it found the
strip running into the frame's solid bottom bar in shelf mode (also before this change); the bar is now slotted.
All checks pass.

## Pin hole moved
The pin and its holes moved 0.9 mm toward the lid (centre 2.9 mm from the contact face, was 3.8): the 5.4 mm
hole now ends 0.8 mm inside the runner's edge (it broke through by 0.1 before); the pin stays 0.4 mm clear of
the lid rail. All checks rerun and pass.

## Frame-to-shell joint (`src/frame_joint.py`, sheet SL-003, `src/check_joint.py`)
For a ready-made shell: nothing on the shell changes (no holes, tongue, windows or clips).
- Each 6061-T6 frame gets a HIDDEN bonding skirt: a 1.5 mm wall standing 15 mm out of the frame's body-side
  face INSIDE the shell, along the sides, the rounded corners (R13) and the top, 0.5 mm clear of the shell's
  inner wall for the adhesive. From outside only the shell and the frame show.
- Bond with a flexible structural adhesive for PC to aluminium (MS polymer or PU with the maker's PC primer), or
  acrylic foam tape of the gap's thickness. Not epoxy or cyanoacrylate (they can crack PC). Bond area about
  15 x 1200 mm per frame.
- Each frame is three members, split at z = 224.3 (where the T-slot ends, as in sliding3's front frame): a top
  member across the full width and two side members (STEPs `body_frame_{front,back}_{top,side_L,side_R}.step`).
  Assembly: slide each lid's runners into the side members' T-slots from the top, then fit the top member (its
  top plug closes the slot). The slot's 2.3 mm side walls leave no room for screws at the butt joint: each member
  is held by its own skirt bond to the shell, and the butt faces are bonded too.
- Room for the skirt: the front U spacer (sliding3 part 27, a 4 mm U strip just inside the shell's front edge),
  the back panel (37) and the bar under the top front (38) are trimmed 2.2 mm in from the shell's inner wall
  (0.2 mm clear of the skirt; they can be bonded to it). The two top latches (29, 30) are unchanged; the skirt is
  notched around them (0.3 mm clear).
- Checked: 0.5 mm gap to the shell; skirt clear of every body part, the lock parts, the lids and the runners over
  the full travel; runner sweep clear of the new frames. Pre-existing in the model, not changed: the shell's top
  front edge reaches 1.8 mm into the front frame (1286 mm³), and the top latches reach 2.2 mm into it.
- Earlier versions: 12 POM clips with a tongue in the shell (dropped: shell changes), then an outer skirt over
  the shell's edge (replaced by this hidden one).

## Revision for sliding3.stp
- Same coordinates as sliding2. sliding3 already held an earlier revision of the lock on the front lid only
  (runners with the old pin-hole position, stop inserts, a three-piece front frame with the old holes, a groove
  filler) and a reworked back frame. These 9 parts are replaced by the current parts on BOTH lids: runners,
  stops, top plugs, pin housings, plungers, and T-slot frames made from sliding2's original frames (three members each, see above).
- The four side latches and six tabs are gone in sliding3 (as the user removed them); nothing to replace.
- Fixed: the front lid's two runners were missing the 2.5 mm lead-in chamfer (its sketch plane was flipped on that lid); all four have it now.
- All lock checks rerun and pass (lid rail ↔ frame face contact at the top of travel is a flat contact, now filtered).

## Revision for sliding2.stp
- The model moved 1020 mm along -y; the foot hinges, the joining rod and most runner strips are gone; two
  blocks (11.5 x 12 x 43.8) were added at the bottom of the front lid's side rails.
- The runner strip now ends at z -474 (2.6 mm above those blocks) and the lock pin moved up 10 mm to z -140
  (shelf mode), so hole B (-469) still fits on the strip. Housing moved with it. Travel, T-slot, stop and plug
  unchanged.
- The bottom comes from sliding2 itself (a surface body); the casters still come from
  `3d_printing_combined_manufacture2.stp` (sliding2 has none). The rod and corner plates are no longer added.

## The suitcase bottom (first version)
The sliding file holds the bottom as a surface body (not a solid) and has no casters. The bottom, the four
swivel casters, the joining rod under the bottom and the two corner plates are taken from
`3d_printing_combined_manufacture2.stp` and moved into place (`src/extra_body.py`; the two files' bottoms
are the same part, 1507.8 mm apart in x and 327.7 mm in y). They are in the viewer, the assembly STEPs
and sheet SL-001. In suitcase mode those two corner plates overlap the front lid's foot hinges by 15 mm³
(both are parts of the uploaded models, not of the lock).

## Changes and open points
- Travel is 329 mm (lid flush with body top 280 and rail end with body bottom −177); the file implied 333.
- The lids' foot hinges reach 9–13 mm into the frame's bottom end in suitcase mode in the original model; the
  new parts were kept above that zone, but the hinge itself still touches the frame (already so in the file).
- The pin spring is specified as moulded plastic; a small steel spring is the fallback if testing shows creep.
