# Galactic

A binary image classifier for merging and round smooth galaxies. A compact PyTorch CNN learns from Galaxy10 DECaLS telescope images with random initial weights.

The trained model scored **97.78% accuracy** on 675 held-out images. See the [evaluation report](docs/results.md) and [checkpoint](models/galaxy-cnn.pt). The reported run used Apple MPS. The Colab notebook reproduces the experiment on CUDA.

## Try the web app

The Next.js app can classify an example or your own telescope image using the included checkpoint. Follow the [local setup](frontend/README.md).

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
