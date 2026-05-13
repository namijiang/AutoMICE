# AutoMICE Docker Reference

> AutoMICE is **not** distributed via Docker Hub.
> The image is published as a single archive on the Hugging Face model repo
> [`namijiang98/AutoMICE`](https://huggingface.co/namijiang98/AutoMICE)
> as `automice-image.tar.gz`. End-users restore it with `docker load`.

## Tag

After installation the image is tagged simply as:

```
automice:latest
```

Base: `pytorch/pytorch:2.0.1-cuda11.7-cudnn8-runtime` (~3 GB). Final image
including pretrained weights and Python dependencies: ~8.5 GB on disk
(~3-5 GB compressed for distribution).

## Install (end-user)

```bash
git clone https://github.com/namijiang/AutoMICE.git
cd AutoMICE
./scripts/install_from_hf.sh
```

What the installer does:

1. Downloads `automice-image.tar.gz` from
   `https://huggingface.co/namijiang98/AutoMICE/resolve/main/automice-image.tar.gz`
   into `~/.cache/automice/`.
2. Pipes it through `gunzip` into `docker load` (~1 minute on SSD).
3. Leaves you with `automice:latest` ready to run.

If you are working **offline** but have the tarball already, point the
installer at it:

```bash
ARCHIVE=/path/to/automice-image.tar.gz ./scripts/install_from_hf.sh
```

You can also bypass the script entirely:

```bash
curl -L -o automice-image.tar.gz \
    https://huggingface.co/namijiang98/AutoMICE/resolve/main/automice-image.tar.gz
gunzip -c automice-image.tar.gz | docker load
```

## Volume contract

The container exposes two well-known mount points so that the same command
works on any host:

| Container path | Role             | Read/write |
|:---------------|:-----------------|:-----------|
| `/data`        | input NIfTI dir  | read-only  |
| `/results`     | output mask dir  | read-write |

Mapping your local folders into them is mandatory:

```bash
-v /host/path/to/inputs:/data:ro
-v /host/path/to/outputs:/results
```

The paper's local layout maps cleanly:

```
SwinUNETR/MouseSeg/dataset/outside           -> /data
SwinUNETR/MouseSeg/outputs/inference_outside -> /results
```

## CLI cheatsheet

Every flag of the host `automice` CLI is also valid inside the container:

```bash
docker run --rm automice:latest --help

# Defaults (= paper / test4 configuration)
automice --data /data --results /results \
         --device auto \
         --feature_size 36 \
         --roi_x 128 --roi_y 128 --roi_z 128 \
         --space_x 0.2 --space_y 0.2 --space_z 0.2 \
         --a_min -1000 --a_max 5000 \
         --infer_overlap 0.8 \
         --sw_batch_size 4 \
         --suffix _seg
```

## GPU vs CPU

* **GPU (recommended)** — add `--gpus all` and ensure
  [`nvidia-container-toolkit`](https://github.com/NVIDIA/nvidia-container-toolkit)
  is installed on the host.
* **CPU only** — drop `--gpus all` and pass `--device cpu`. Expect ~30–60×
  slower runtimes on a typical CT volume.

## Custom weights

The image embeds the `test4` checkpoint at `/opt/automice/weights/model.pt`.
You can override it without rebuilding:

```bash
docker run --gpus all --rm \
    -v /host/inputs:/data \
    -v /host/outputs:/results \
    -v /host/path/to/my_model.pt:/opt/custom/model.pt:ro \
    -e AUTOMICE_WEIGHTS=/opt/custom/model.pt \
    automice:latest \
    --data /data --results /results
```

Or simply pass `--weights /opt/custom/model.pt`.

## Building (maintainer)

```bash
# 1. Make sure the test4 checkpoint is at one of:
#    ../../pretrained_models/test4/model.pt   (the paper layout)
#    ./weights/model.pt                       (release layout)
#    or set MODEL_SRC=/abs/path/to/model.pt
./scripts/build_docker.sh                  # tag = automice:latest
./scripts/build_docker.sh v1.0.0           # additional version tag

# 2. Smoke test
./scripts/run_docker.sh \
    /path/to/inputs \
    /path/to/outputs

# 3. Export to a single tarball
./scripts/save_docker_image.sh             # writes ./release/automice-image.tar.gz

# 4. Upload to Hugging Face (model.pt + image tarball in one go)
./scripts/upload_release_to_hf.sh
```

## Reproducibility

To pin a release for a paper or grant report, prefer the **versioned**
filename on Hugging Face (e.g. `automice-image-v1.0.0.tar.gz`) and quote
both the `sha256` of the archive and the `IMAGE ID` reported by
`docker images automice`. Anyone can later download the exact archive and
get the identical image you used.
