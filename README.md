# Galaxy Collision Lab

A binary image classifier for merging and round smooth galaxies. A compact PyTorch CNN learns from Galaxy10 DECaLS telescope images with random initial weights.

## Train in Google Colab

Open [notebooks/train_colab.ipynb](notebooks/train_colab.ipynb) in Colab and select a GPU runtime. From the repository root, create the code bundle for the notebook's upload cell:

```bash
git archive --format=zip --output=galaxy-code.zip HEAD backend requirements.txt
```

The notebook downloads and verifies the official 2.54 GB dataset, prepares the two classes, trains the CNN, then exports the best checkpoint and held-out evaluation files.

## Train locally

Run from the repository root with Python 3.11 or 3.12.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m backend.galaxy.data
python -m backend.galaxy.train
python -m backend.galaxy.evaluate
```

Training automatically selects CUDA, Apple MPS, or CPU. Use a new `--run` directory for each experiment. Evaluate the final checkpoint after selecting its configuration with validation results. The output includes a checkpoint, training history, test metrics, and per-image test predictions.

The [research notes](docs/research.md) describe how the data are labeled, how the holdout is constructed, and why the model uses rotation augmentation.
