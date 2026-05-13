# AutoMICE Standard Operating Procedure (SOP)

This SOP describes the **recommended end-to-end workflow** for using
AutoMICE on a new batch of mouse micro-CT scans, from raw scanner output
to QC-ready segmentation masks.

> Target audience: imaging scientists, RT physicists, and lab members who
> need reproducible mouse multi-organ contours without retraining the model.

---

## 1. Pre-flight checks

| Item                    | Recommended                              |
|:------------------------|:-----------------------------------------|
| Operating system        | Linux (Ubuntu 20.04+) or macOS or Windows + WSL2 |
| GPU                     | NVIDIA GPU with ≥ 8 GB VRAM (CUDA 11+)   |
| GPU drivers             | NVIDIA driver ≥ 515 + nvidia-container-toolkit |
| Disk                    | ≥ 20 GB free (image archive + loaded image) |
| Docker                  | Engine ≥ 20.10                           |
| Input format            | NIfTI (`.nii` / `.nii.gz`)               |
| Scanner intensity scale | Hounsfield units (-1000 → 5000 HU clip)  |

CPU-only inference is supported but ~30–60× slower than GPU.

---

## 2. Organise inputs

AutoMICE walks the input directory non-recursively first (then recursively
if nothing is found at the top level). The simplest layout is:

```
my_study/
├── inputs/
│   ├── mouse_001.nii.gz
│   ├── mouse_002.nii.gz
│   └── mouse_003.nii.gz
└── outputs/                # will be created automatically
```

If your data comes from the scanner as DICOM, convert it first:

```bash
python -m automice.dicom_to_nifti \
    --input  /path/to/raw_dicom_root \
    --output my_study/inputs
```

See [`DATA_PREPARATION.md`](DATA_PREPARATION.md) for more details and edge
cases (4D series, multiple acquisitions per mouse, etc.).

---

## 3. Install the Docker image

AutoMICE ships its image as a single `automice-image.tar.gz` on the
Hugging Face model repo
[`namijiang98/AutoMICE`](https://huggingface.co/namijiang98/AutoMICE)
(no Docker Hub account required).

One-time install:

```bash
git clone https://github.com/namijiang/AutoMICE.git
cd AutoMICE
./scripts/install_from_hf.sh
```

This downloads the tarball into `~/.cache/automice/` (~3-5 GB) and runs
`docker load`, leaving you with `automice:latest`.

To pin a reproducible version (recommended for publications), grab the
versioned filename (e.g. `automice-image-v1.0.0.tar.gz`) directly:

```bash
curl -L -o automice.tar.gz \
    https://huggingface.co/namijiang98/AutoMICE/resolve/main/automice-image-v1.0.0.tar.gz
gunzip -c automice.tar.gz | docker load
```

---

## 4. Run inference

The canonical command:

```bash
docker run --gpus all --rm \
    -v "$(pwd)/my_study/inputs":/data:ro \
    -v "$(pwd)/my_study/outputs":/results \
    automice:latest \
    --data /data --results /results
```

What happens inside the container:

1. Scan `/data` for `.nii.gz` / `.nii` files.
2. For each volume:
   - resample to **0.2 mm isotropic**;
   - clip intensities to `[-1000, 5000] HU` → `[0, 1]`;
   - run **Swin UNETR (`feature_size=36`)** with 128³ ROI and
     **0.8 sliding-window overlap**, Gaussian blending;
   - argmax over 8 channels → discrete label volume;
   - resample back to the **original voxel grid** using nearest-neighbour;
   - save to `/results/<original_stem>_seg.nii.gz`.

Expected per-volume runtime on an RTX 3090: **30–90 s**.

### Common overrides

| Flag                | Effect                                        |
|:--------------------|:----------------------------------------------|
| `--device cpu`      | Force CPU (debugging / GPU-less hosts)        |
| `--infer_overlap 0.5` | Faster, slightly noisier                    |
| `--roi_x 96 --roi_y 96 --roi_z 96` | Lower VRAM (use with overlap 0.5) |
| `--suffix _automice` | Change output filename suffix                |

The full list of options:

```bash
docker run --rm automice:latest --help
```

---

## 5. Quality control

Open the output `*_seg.nii.gz` alongside the input CT in 3D Slicer / ITK-SNAP
and verify:

- All 7 organs are present and not swapped (e.g. left/right kidney).
- No "floating islands" outside the body cavity. If you see them, increase
  `--infer_overlap` to 0.85 or `--roi_x/_y/_z 96`.
- Lung is connected and continuous; if fragmented, check that the input HU
  scale is correct (re-export from the scanner if it is in raw counts).

A spreadsheet of voxel counts per organ is printed to stdout for each scan
and can be redirected to a log file:

```bash
docker run --gpus all --rm ... > my_study/outputs/run.log 2>&1
```

---

## 6. Reproducibility checklist for publications

When reporting results that use AutoMICE, please include:

1. The exact image tarball used (versioned filename and SHA-256 hash from
   the Hugging Face repo) and the resulting `IMAGE ID` reported by
   `docker images automice`.
2. The CLI flags actually passed (so any non-default `--infer_overlap`, ROI,
   etc. are recorded).
3. The full citation block from [`README.md`](../README.md#-citation).
4. The MONAI version (printed at startup by the container).

---

## 7. Troubleshooting

| Symptom                                            | Likely cause / fix                                      |
|:---------------------------------------------------|:--------------------------------------------------------|
| `Mismatched Dimensions` in 3D Slicer               | You overlaid an old segmentation. Re-export from `/results`. |
| `RuntimeError: CUDA out of memory`                 | Reduce `--sw_batch_size`, ROI, or use `--device cpu`.   |
| All-zeros segmentation                             | Wrong HU scale on input. Check that the values aren't 0–4095 raw counts. |
| `NibabelReader` cannot read DICOM                  | Use `automice.dicom_to_nifti` to convert first.          |
| Empty `/results`                                   | `/data` mount is empty inside the container — verify the `-v` path. |
| `permission denied` on `/var/run/docker.sock`      | Add yourself to the `docker` group: `sudo usermod -aG docker $USER && newgrp docker`. |

Issues that aren't covered above can be filed at
<https://github.com/namijiang/AutoMICE/issues>.
