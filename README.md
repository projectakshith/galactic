# Galactic

Two PyTorch CNNs trained from scratch on Galaxy10 DECaLS telescope images. **Merger check** distinguishes merging and round smooth galaxies. **Galaxy type** ranks ten galaxy morphologies.

The trained model scored **97.78% accuracy** on 675 held-out images. See the [evaluation report](docs/results.md) and [checkpoint](models/galaxy-cnn.pt). The reported run used Apple MPS. The Colab notebook reproduces the experiment on CUDA.

**Galaxy type** scored 86.30% top-1 and 97.84% top-3 accuracy on 2,643 held-out images. See the [morphology report](docs/morphology.md).

## Try the web app

The Next.js app can classify an example or your own telescope image using the included checkpoints. Follow the [local setup](frontend/README.md).

## Train in Google Colab

Open [notebooks/train_colab.ipynb](notebooks/train_colab.ipynb) in Colab and select a GPU runtime. From the repository root, create the code bundle for the notebook's upload cell:

```bash
git archive --format=zip --output=galaxy-code.zip HEAD backend requirements.txt
```

Choose a task in the notebook. It downloads and verifies the official 2.54 GB dataset, trains the selected CNN, and exports its checkpoint and held-out evaluation.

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

For the ten-class model:

```bash
python -m backend.galaxy.data --morphology
python -m backend.morphology.train
python -m backend.morphology.evaluate
```

Training automatically selects CUDA, Apple MPS, or CPU. Use a new `--run` directory for each experiment. The output includes a checkpoint, training history, and test metrics.

The [research notes](docs/research.md) describe how the data are labeled, how the holdout is constructed, and why the model uses rotation augmentation.
