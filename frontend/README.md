# Galactic frontend

Run the app with Node.js 22 and Python 3.11 or 3.12. The repository includes the trained checkpoint, so the classifier can run without downloading the training dataset.

From the repository root, start the Python service:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r backend/requirements-api.txt
.venv/bin/python -m uvicorn backend.api:app --host 127.0.0.1 --port 8000
```

In a second terminal, start Next.js:

```bash
cd frontend
npm ci
npm run dev
```

Open [localhost:3000](http://localhost:3000). Pick an example or upload a JPG, PNG, or WebP, then click **Classify galaxy**. The model classifies the center square of the image. The merger score is the raw model output.

The Next.js route forwards image bytes to the Python service. Set `GALACTIC_API_URL` in `frontend/.env.local` to use a different backend address.

Example images are optical cutouts from the [DESI Legacy Imaging Surveys](https://www.legacysurvey.org/acknowledgment/). [NGC 2623](https://www.legacysurvey.org/viewer/jpeg-cutout?ra=129.60042&dec=25.75424&layer=ls-dr10&pixscale=0.524&size=256&bands=grz) · [NGC 1132](https://www.legacysurvey.org/viewer/jpeg-cutout?ra=43.21625&dec=-1.27444&layer=ls-dr10&pixscale=0.524&size=256&bands=grz).
