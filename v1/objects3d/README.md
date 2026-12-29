# objects3d: truth for evaluating static 3D objects

- `truth.py`: local ground height, the visible part of each object (centre, extent, class), one-to-one matching, recall and precision from the same pairs, counts with
  Wilson intervals. Needs numpy only.
- `split.json`: which recordings may be used for tuning and which are held out, by whole towns. For masks from the prototype
  chair student only Town02 is held out: it was trained on the chair recordings of the other towns.
- Test: `python3 -m unittest discover -s v1/objects3d`

The targets come from the simulator's range and class images, so they say what a camera could see. They need truth boxes, which
exist for Town01, Town02 and Town05 only.

## Level 0: drawn scenes for the side objects

Upright posts and boxes on flat ground, seen through the chair's eight views on an 8 m pass, with exact truth and chosen errors. It tests the method's
geometry, not its use on real images: shapes are ideal, the ground is flat, and each object's mask is right to about a pixel.

- `scenes.py` draws, `score_boxes.py` scores plain box dicts and never imports the method, `level0.py` applies the errors and runs a method given with `--fit`
  (the directory of chariot-spatial's `side_objects.py`), the ground-contact baseline and the voxel-hull baseline (which needs OpenCV and SciPy).
- `rigs.json`: the nominal (v3) and measured (v4) camera positions of chariot-device's geometry.
- Seeds 0 to 99 are for the reported run; develop on seeds from 1000 up.

| Term | Meaning |
|---|---|
| near surface | distance from base_link to the nearest point of the footprint, at the true closest approach; the box is carried into the chair's frame with the odometry of that moment |
| match | one to one, nearest centres first, footprints at most 0.5 m apart |
| pair covered by one box | at least 80 % of both footprints inside the box grown by 0.10 m |
| in ellipse | the centre inside the stated 95 % ellipse, in the chair's frame (one pose's stated noise added) and, `_map`, in the odometry's |
| no box | among objects at least 30 px large in more than 5 frames within 4 m |

Cases: `noise` = masks about 1 px, poses 2 cm and 0.5 deg, new in every frame. All others add to it: `heading1` 1 deg per 5 m, `mount` each camera 1 deg and
2 cm off, `pitch` 1 deg, `time50` 50 ms, `all` = these four, `missing` 20 % of the masks, `merge30` / `merge100` the pair as one mask in 30 % / all of the frames.
`--scale` multiplies a constant error. `mount_yaw` and `mount_xy` are the two parts of `mount` alone.

- `--early`: also judges the box as it stood 1 s and 2 s before the closest approach, by its distance from where the chair will then be closest. An object the
  pass had shown for fewer than 5 frames by then cannot have a box: `pass_too_young`.
- `--budget`: the constant errors the method is told of. `none`; `case` = exactly the errors of the case; `full`, `half`, `quarter` = all four at that size, whatever
  the case. Several may be given, separated by commas.
- `near_reported` is the method's safe distance, `near_min` the nearer of fit and contact without a margin.
- Seeds 100 to 199 are for the second reported run (early boxes and budgets), 200 to 499 for the third (objects ahead, roll, common yaw).
- `--ahead` (for `draw` and `run`): the chair drives towards one object and stops 1.0 to 1.5 m before it. Only that object is reported, without the 20 deg bearing rule.
- Cases `roll` (each camera about its optical axis), `yaw_all` (all cameras the same way) and `all6` (those two and the four of `all`). `--budget half6` states all six at half size.
- Seeds from 500 up are for the fourth reported run (clearance, corrected scoring, closer views).

### Clearance

Distance from base_link is not clearance: an object can be far enough away and still stand in the chair's way. `clearance.py` drives the chair's rectangle on.

- `--limits`: the chair's limits file (`config/geometry/limits/safety_limits.json` of chariot); the rectangle is its `driving` entry. Without it nothing here is computed.
- **Free length**: how far the chair can drive on from its place at that moment, along the arc of the curvature it is told to drive, until the rectangle touches an
  object; steps of 1 cm, at most 4 m. The truth uses all true objects, the report all reported boxes together, so a missed object and a stray box both count.
- A reported box is moved, never widened, until its near surface is at the reported distance: `<budget>:own` from the pose the chair believes in (the bars judge this one),
  `<budget>:true_path` from the closest place of the true way. `fit` is the fit alone, not moved.
- `false_clear`: reported free length more than 0.10 m too long, with the 95 % upper bound of its share. `false_blocked`: more than 0.20 m too short.
- Asked at the stop, 1 s and 2 s before it (`--ahead`), else every second from 2 s after the start.
- `in_the_way`, `beside`: each object by itself, seen in more than 5 frames **up to that moment**; the younger ones are counted apart. `missing`: no box matched;
  per budget the number reported more than 0.10 m too far.
- Limit: the drawn chair drives exactly what it is told. Slip is not tested.

Other options and counts:

- `--sign`, `--turn`, `--yaw_sign`: fix the sign of the pitch error, of the heading drift and of the common yaw (+ = left). A real chair has one sign for good, so the worse one is the
  result. Compare the two signs on the same scenes: splitting scenes by a randomly drawn sign compares the scenes. `by_side` splits by the side of the path.
- `--shift`: all label images moved up by that many pixels (161 pixels are the focal length: 1 pixel is 0.36 deg of pitch).
- `--contact`: ground contact only from masks up to this many times the track's nearest range (`contact_range` of the method); 0 = the method's default.
- `pair_strict`: a pair counts once. Found as two if two boxes each overlap their own object; covered by one box if it holds 80 % of both and its near edge is at most 0.10 m
  farther than the nearer member's. `in_ellipse_all` leaves out only merged pairs. The older counts stay beside both.

### Verdict

`verdict.py` reads the result files and prints every bar with its count, share and one-sided 95 % upper bound, and the comparison of two contact rules. Errors at half size; budgets:
the case's own, and all six at half size. The bars judge shares, not the bounds. They are development bars, not safety targets.

| Bar | Most |
|---|---|
| false clear over 0.10 m, scenes ahead: at the stop / 1 s / 2 s before | 2 / 2 / 5 % |
| missing, or reported over 0.10 m too far, objects in the swept path: 1 s / 2 s before | 5 / 5 % |
| radial distance over 0.10 m too far, boxes found: after the pass / 1 s / 2 s before (the bar of the first three records) | 5 / 5 / 5 % |
| noise only, the fit after the pass | within 0.20 m at least 90 %, ellipse 90 to 98 %, no box at most 5 %, pairs at least 95 % |

- **Worst case**: all six errors, pitch +, heading drift and common yaw turning opposite ways; the two mirror images count together and are also printed apart.
- **Contact rule**: closer views (`--contact 1.5`) replace the present contact if in no case, for no budget and at no moment they fail in more scenes, by a net of over 1 % of the case's
  scenes. A scene fails by a false clear, or by an object missing or too far (ahead: in the swept path; beside: any object). Same scenes for both. Scenes where only one of the two fails
  are listed in each direction.
