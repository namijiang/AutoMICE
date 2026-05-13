# Examples

This folder shows the expected input/output layout for AutoMICE.

```
examples/
├── inputs/                 # put your *.nii.gz volumes here
│   └── mouse_001.nii.gz    # (not included in the repo)
└── outputs/                # AutoMICE writes *_seg.nii.gz here
```

The repository ships **without** any actual CT data; please add your own
volumes to `inputs/` before running:

```bash
automice --data examples/inputs --results examples/outputs
```

For Docker (after `./scripts/install_from_hf.sh`):

```bash
docker run --gpus all --rm \
    -v "$(pwd)/examples/inputs":/data:ro \
    -v "$(pwd)/examples/outputs":/results \
    automice:latest \
    --data /data --results /results
```
