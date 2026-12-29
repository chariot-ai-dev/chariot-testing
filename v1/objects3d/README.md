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
