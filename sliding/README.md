# Sliding lids → shelf: lock mechanism

Built on `3d_printing_combined_manufacture_sliding2.stp` (earlier: `…_sliding.stp`) (the suitcase upright, both lids slid 329 mm down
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
- **Stop insert** (slot bottom, z −168…−160) and **top plug** (slot top): end stops for the slider.
- Suitcase → shelf: pull both knobs of a lid, the lid slides down by its weight, the pins click into A.
  Shelf → suitcase: unload, hold the body, pull the knobs, the body lowers, the pins click into B.

## Checked
- Runners over 0…329 mm (every 15 mm and both ends): clear of frame, stop, plug and housing; all 4 corners.
- Whole lids (incl. the foot hinges) vs the new parts: clear. Beyond the original model: front lid rail ↔
  frame face contact 1.6 mm³ at the top of travel (≤0.02 mm).
- Pins fully seated (no overlap) at both ends; pin clear of the frame and the housing engaged and pulled.
- Shelf mode: slider on its stop (0.0 gap). Suitcase mode: slider 0.3 under the top plug.
- Load (estimate, not tested): Ø5 POM pin in shear ≈ 590 N each, 240 kg for four.

## Pin hole moved
The pin and its holes moved 0.9 mm toward the lid (centre 2.9 mm from the contact face, was 3.8): the 5.4 mm
hole now ends 0.8 mm inside the runner's edge (it broke through by 0.1 before); the pin stays 0.4 mm clear of
the lid rail. All checks rerun and pass.

## Frame-to-shell joint (`src/frame_joint.py`, sheet SL-003, `src/check_joint.py`)
Front and back frames (6061-T6 extrusion) to the PC shell, no metal fasteners:
- Tongue and groove: 1.5 mm tongue on the shell edge (its 4.46 wall less 1.35 each side) in a 1.75 mm groove in the
  frame's body-side face, 0.3 clear each side, filled with flexible adhesive (MS polymer or PU; no epoxy or
  cyanoacrylate on PC). 1.0 mm of aluminium remains between the groove and the T-slot. Carries the body's
  weight in bearing along the edge.
- 12 POM snap clips (3 per side member): hook into a 1.2 mm groove along the frame's inner face (extrusion
  feature), barb into a 3 x 9 window in the shell wall, 1 mm longer than the clip for PC/aluminium expansion.
  They replace the six placeholder tabs. Small notches in the front and back panels where the clips pass.
- Checked: tongue clear in its groove (0.22-0.3), clips touch frame and shell with no overlap, lids, runners
  and lock parts clear of the clips over the full travel, runner sweep clear of the new frames. The front frame
  still overlaps the shell by 603 mm3 where the original model already did (1288 mm3 before).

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
