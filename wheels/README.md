# Detachable wheels for the suitcase base

Built on `suitcase_base.stp` (one solid: the shell's bottom cap, an open-top tray 321.4 x 169 x 42.8 mm with 4.46 mm
walls; kept in its own coordinates, z up, bottom face at z = -220). Source: `src/wheel_socket.py`. Checks:
`src/check_wheels.py` -> `build/checks_wheels.json`. Exports: `src/export.py` -> `exports/STEP/`. Viewer:
`viewer/index.html` (built by `viewer/build.py`).

## Design (per corner, 4 per suitcase)
- **Height:** ground 50 mm below the base's bottom face (wheels touch at z = -270).
- **Wheel unit (detachable):** steel Ø8 stem with a Ø6 groove, Ø22 collar bearing on the base, POM swivel arm with
  10 mm trail, twin Ø36 x 9 wheels (TPU tyre) with hub caps, as in the reference photo. The unit swivels on its stem.
- **Socket:** a Ø22 boss moulded on the base floor (14 mm tall), Ø8.3 bore through the floor with a lead-in. Stem
  axes 36 mm in from the base's outer edges, so a full swivel stays inside the footprint.
- **Latch:** POM keyhole slider (2 mm plate) in a channel under a POM socket cap (2 pegs, bonded). A steel spring
  (Ø4, 0.4 wire, 5 coils, 9 free) pushes it so its 6.3 mm slot sits in the stem's groove. Its tab comes through a
  floor slot as the release button, 3 mm proud of the base bottom, toward the base's centre.
- **Use:** push a wheel in and it clicks (the stem's cone cams the slider on the slot's chamfer). For shelf mode,
  slide the button 3.5 mm toward the wheel: the Ø8.6 hole lines up with the stem and the wheel drops out.

## Checked (all four corners)
- Seated: no overlap with the base, cap, slider or spring. Pulled 1 mm while locked: blocked by the slider.
- Released: free to drop (0-20 mm checked). Inserting: the stem tip meets the slot's chamfer.
- Slider (locked and released), spring and cap clear of the base and of each other.
- Swivel 0-360° (every 20°): clear of the base, the buttons, the caps and the other wheels; inside the footprint.

## Open points
- The base file's position differs from the sliding models' body (x 6180 vs 7164, depth 169 vs 185 mm between
  the frames); the wheels are modelled on the base as uploaded.
- Spring and stem are bought parts (steel); the cap is bonded, so a wheel socket is serviced from inside the base.

## Version 2: corner spinner wheels (`src/spinner.py`, `src/check_spinner.py`, `viewer/spinner.html`)
Twin-wheel swivel casters in the style of those used with the sliding-lid model, sized from the reference photo
(Ø50 wheels, housing ~124 mm across its diagonal, 4 screws on a 27 / 27 / 32 / 54 mm pattern). Fixed, not detachable.
- Ground 50 mm below the base's bottom face: the wheels' tops are level with that face, so the swivel sits inside
  the base. Each corner of the base becomes a **wheel slot**: a 92 x 80 mm recess with its ceiling at z -198
  (22 mm up), 4.46 mm ceiling and inner walls like the rest of the base, 4 x Ø4.5 screw holes.
- **Housing** (PP or POM): fills the slot flush with the base's sides and its R17.54 bottom edge (diagonal 122 mm),
  0.3 mm off the inner walls; 8 mm top plate, Ø77.4 wheel well open below, Ø22 bearing boss, 4 x Ø3.3 pilots for
  M4 x 12 screws driven from inside the base.
- **Fork**: steel Ø8 kingpin, Ø22 swivel disc 2 mm above the wheels, leg with 10 mm trail, Ø14 hub; 2 x Ø50 x 11
  wheels 6 mm apart on a Ø6 axle, silver hub caps.
- Checked (every corner): housing in its slot with no overlap; wheels on the ground (z -270); swivel every 15°
  clear of the housing, the base, the screws and the other wheels; a swivelled wheel reaches at most 0.76 mm past
  the base's outline. The photo's 105 mm overall height includes a shroud up the shell's side; this housing ends
  at the base's height (92.8 mm to the ground).
- STEPs: `exports/STEP/spinner/`.
