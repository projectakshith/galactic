# Galactic

A full-stack galaxy morphology classifier built around two custom **PyTorch Residual CNNs** trained from random initialization on **Galaxy10 DECaLS** telescope cutouts—paired with a **FastAPI** inference service and a **Next.js** web app.

<img width="1878" height="791" alt="image" src="https://github.com/user-attachments/assets/33b165ce-51eb-4f2c-ab4e-697d73980730" />
<img width="1869" height="576" alt="image" src="https://github.com/user-attachments/assets/a9ef832a-85ad-469e-a6d0-8fcb00b98a6a" />
<img width="1909" height="906" alt="image" src="https://github.com/user-attachments/assets/e77e8a2f-439f-4912-9caf-425c900bdaa4" />


## What's Inside

- **Single galaxy classification (`/classify`):** Ranks the top-3 morphological classes across all 10 Galaxy10 DECaLS categories (`Disturbed`, `Merging`, `Round smooth`, `In-between smooth`, `Cigar-shaped smooth`, `Barred spiral`, `Unbarred tight spiral`, `Unbarred loose spiral`, `Edge-on without bulge`, `Edge-on with bulge`).
- **Wide-field scan (`Field scan`):** Isolates extended galaxies in deep-field images, filters out sharp point-like star cores, batch-classifies up to 16 targets in one pass, and lets you hover any bounding box to expand and inspect it. Includes a standalone offline **Deep field cluster** demo.
- **4-view rotation invariance:** Averages raw logits across four `90°` rotations (`0°`, `90°`, `180°`, `270°`) at inference.
- **Leakage-free dataset pipeline:** Deduplicates cutouts by SHA-256 and clusters nearby targets by sky coordinates (`DBSCAN` haversine) before creating disjoint `~70 / 15 / 15` splits.

## Model Results

| Model | Task | Parameters | Held-out Split | Accuracy | Report |
|---|---|---:|---:|---:|---|
| `MorphologyCNN` | 10-class galaxy type | 1,220,386 | 2,643 images | **86.30%** top-1 · **97.84%** top-3 | [docs/morphology.md](docs/morphology.md) |
| `GalaxyCNN` | Binary (`Round smooth` vs `Merging`) | 434,073 | 675 images | **97.78%** (0.9979 ROC AUC) | [docs/results.md](docs/results.md) |

## Quick Start (Web App)

The repository includes the trained checkpoints ([galaxy-morphology.pt](models/galaxy-morphology.pt) and [galaxy-cnn.pt](models/galaxy-cnn.pt)), so you can run the app without downloading the 2.54 GB training dataset.

### 1. Start the FastAPI backend

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows:     .\.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements-api.txt
python -m uvicorn backend.api:app --host 127.0.0.1 --port 8000
```

### 2. Start the Next.js frontend

```bash
cd frontend
npm ci
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) for the overview page and [http://localhost:3000/classify](http://localhost:3000/classify) for the interactive classifier (supports upload, drag-and-drop, and `Ctrl+V` clipboard paste). See [frontend/README.md](frontend/README.md) for environment options.

## Project Structure

```text
backend/
  api.py                   FastAPI server (POST /predict?task=morphology|field|merger)
  galaxy/                  Dataset prep, sky-grouped splitting, binary GalaxyCNN
  morphology/              10-class MorphologyCNN, training, evaluation, FieldScanner
frontend/
  app/page.tsx             Landing page (/)
  app/classify/page.tsx    Classifier workbench (/classify)
  app/api/predict/route.ts Next.js API proxy to FastAPI
  components/              Workbench UI, result bars, hover-zoom crop preview
models/                    Saved checkpoints (.pt) and evaluation metrics (.json)
docs/                      Experiment design, binary & 10-class reports
notebooks/                 Colab training notebook
```

## Train in Google Colab

Open [notebooks/train_colab.ipynb](notebooks/train_colab.ipynb) in Colab and select a GPU runtime. From the repository root, bundle the training code:

```bash
git archive --format=zip --output=galaxy-code.zip HEAD backend requirements.txt
```

The notebook downloads and verifies the official 2.54 GB Galaxy10 DECaLS HDF5 dataset, trains the selected CNN, and exports its checkpoint and held-out evaluation files.

## Train Locally

Run from the repository root with Python 3.11+:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

# 10-class morphology CNN
python -m backend.galaxy.data --morphology
python -m backend.morphology.train
python -m backend.morphology.evaluate

# Binary merger CNN
python -m backend.galaxy.data
python -m backend.galaxy.train
python -m backend.galaxy.evaluate
```

Training automatically selects CUDA, Apple MPS, or CPU. See [docs/research.md](docs/research.md) for labeling details, holdout construction, and rotation augmentation notes.
