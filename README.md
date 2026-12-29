# ReleaseGuard App

ReleaseGuard is a learning project for practicing DevSecOps and GitOps delivery.
This repository contains the Flask application and its tests.

## Run locally in Ubuntu

From this repository folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python run.py
```

The app listens only on this computer at `http://127.0.0.1:5000`.
Its health endpoint is `http://127.0.0.1:5000/health`.

## Build and run with Docker

From this repository folder:

```bash
docker build --tag releaseguard-app:local .
docker run --rm --publish 127.0.0.1:5000:5000 releaseguard-app:local
```

In another terminal, check the health endpoint:

```bash
curl http://127.0.0.1:5000/health
```

The published port is limited to this computer. Press `Ctrl+C` to stop the
container; `--rm` removes the stopped test container, but keeps the image.
