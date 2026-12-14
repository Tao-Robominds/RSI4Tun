# STSD anchor family

Parameterized port of `data/external/Final_all_freeze.ipynb` for the staggered
6-class scan in `data/external/12_1_2_annotation.txt`.

Stage scripts are the current `pipeline/` family, with two STSD-only changes:

- stages 1 and 6 skip the `//X Y Z I Segment Ring` header (`skiprows=1`)
- canonical drive direction defaults to `anchors/stsd/tunnel_meta.json`

`family_mode` is `staggered`. Explicit JSON keys override mode defaults.

## Layout

```
anchors/stsd/
  1_unfolding.py … 6_evaluation.py
  family_io.py, t12_geometry.py, t3_geometry.py, t45_geometry.py
  tunnel_meta.json
  12-1/                 # notebook-extracted parameters
```

Run artifacts go under `data/stsd/`, not under this directory.

```bash
export PROXY4TUN_TUNNEL_META="$PWD/anchors/stsd/tunnel_meta.json"
export PROXY4TUN_SUBSET=12-1
./venv/bin/python -m sam4tun.pipeline \
  data/external/12_1_2_annotation.txt data/stsd/12-1 \
  --profile stsd \
  --params-dir anchors/stsd/12-1 \
  --overwrite
```

Notebook mapping: [`NOTEBOOK_PARITY.md`](NOTEBOOK_PARITY.md).
