# Pretrained weights

Pretrained `model.pt` files are **not** stored in this Git repository (HF
hosts them instead).

## End users

If you only want to run inference, use the all-in-one Docker installer (the
weights are baked into the image):

```bash
./scripts/install_from_hf.sh
```

If you want to run the **Python CLI** directly, fetch the weights from the
AutoMICE Hugging Face model repo:

```bash
pip install -U "huggingface_hub[cli]"
hf download namijiang98/AutoMICE model.pt --local-dir ./weights
```

## Maintainers (rebuilding the Docker image)

`scripts/build_docker.sh` will copy a local checkpoint into this folder
automatically. Provide the source via env var or a default location:

```bash
MODEL_SRC=/abs/path/to/model.pt ./scripts/build_docker.sh
```

This folder is git-tracked but `*.pt` / `*.pth` files inside it are
ignored via `.gitignore`.
