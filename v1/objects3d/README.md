# objects3d: truth for evaluating static 3D objects

- `truth.py`: local ground height, the visible part of each object (centre, extent, class), one-to-one matching, recall and precision from the same pairs, counts with
  Wilson intervals. Needs numpy only.
- `split.json`: which recordings may be used for tuning and which are held out, by whole towns. For masks from the prototype
  chair student only Town02 is held out: it was trained on the chair recordings of the other towns.
- Test: `python3 -m unittest discover -s v1/objects3d`

The targets come from the simulator's range and class images, so they say what a camera could see. They need truth boxes, which
exist for Town01, Town02 and Town05 only.
