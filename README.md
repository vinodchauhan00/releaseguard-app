# ReleaseGuard App

ReleaseGuard is a learning project for practicing DevSecOps and GitOps delivery.
This repository contains the Flask application and its tests.

## Architecture

The application source and deployment configuration are kept in separate
repositories. The Kind cluster is local learning infrastructure, not a
production environment.

```mermaid
flowchart LR
    Dev[Developer] --> AppRepo[Application repository]
    AppRepo --> CI[GitHub Actions: tests and image build]
    CI --> Scan[Trivy: report High; block Critical]
    Scan -->|Critical gate passes| GHCR[GitHub Container Registry]
    CI -->|Commit image SHA| GitOpsRepo[GitOps repository]
    GHCR --> GitOpsRepo
    GitOpsRepo --> Argo[Argo CD watches Git]
    Argo --> Helm[Helm chart]
    Terraform[Terraform: namespace and quota] --> Kind[Local Kind cluster]
    Helm --> Kind
    Kind --> App[ReleaseGuard Flask app]
    App -->|/metrics| Prom[Prometheus - user setup]
    Prom --> Grafana[Grafana dashboard - user setup]
```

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
Prometheus metrics are available at `http://127.0.0.1:5000/metrics`.
Use `releaseguard_http_requests_total` as a Prometheus query after your
Prometheus setup is connected.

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

## Scan the image with Trivy

Run these commands in Ubuntu from this repository folder, after building
`releaseguard-app:local`:

```bash
trivy image --severity HIGH,CRITICAL --table-mode summary releaseguard-app:local
trivy image --severity CRITICAL --exit-code 1 releaseguard-app:local
```

The first command shows High and Critical findings for review. The second is
the policy check: it returns a failing exit code if it finds any Critical
issues. A passing policy check does not mean the image has no vulnerabilities;
High findings still need review. The full baseline and current scan reports
are in `security/trivy-image-baseline.json` and
`security/trivy-image-current.json`.

## GitHub Actions and GHCR

On pushes and pull requests, GitHub Actions runs tests, builds the image,
reports High and Critical findings, and blocks an image if it has Critical
findings. Publishing on `main` is enabled after the one-time setup below; when
enabled, it publishes the image tagged with the commit SHA to
`ghcr.io/vinodchauhan00/releaseguard-app` and updates the tag in the separate
GitOps repository.

To enable publishing, create a fine-grained GitHub token with **Contents: read
and write** access only to `releaseguard-gitops`. Save it in this repository's
Actions secrets as `GITOPS_REPO_TOKEN`, then add the Actions repository
variable `RELEASEGUARD_PUBLISH` with the value `true`. Do not put the token in
a file or share it in chat. GitHub Actions uses its built-in token to publish
the container image. Until the variable is enabled, tests and scans still run
and the publishing steps remain visibly skipped.

Create the token at [GitHub fine-grained personal access tokens](https://github.com/settings/personal-access-tokens/new),
then add it under the app repository's **Settings → Secrets and variables →
Actions**. After the first image is published, make the package public in
[GHCR package settings](https://github.com/users/vinodchauhan00/packages/container/package/releaseguard-app/settings)
so local Argo CD can pull it without a private-registry password. See
[GitHub's container registry guide](https://docs.github.com/packages/working-with-a-github-packages-registry/working-with-the-container-registry)
for details.

## Prometheus and Grafana: your setup

The Flask app exposes its request counter at `/metrics`. I prepared an optional
Helm `ServiceMonitor` for Prometheus Operator; it is disabled until you enable
it in the GitOps chart values.

Official guides:

- [Prometheus overview](https://prometheus.io/docs/introduction/overview/)
- [Prometheus Community kube-prometheus-stack chart](https://github.com/prometheus-community/helm-charts/tree/main/charts/kube-prometheus-stack)
- [Grafana Kubernetes installation with Helm](https://grafana.com/docs/grafana/latest/setup-grafana/installation/helm/)

I did not install this stack for you. When you are ready, run these commands in
PowerShell. They install free, local software into the new Kind cluster; they
do not create cloud resources.

```powershell
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm upgrade --install monitoring prometheus-community/kube-prometheus-stack --namespace monitoring --create-namespace --kube-context kind-releaseguard
kubectl --context kind-releaseguard get pods --namespace monitoring
```

`helm repo add` adds the chart catalog; `helm repo update` refreshes it.
`helm upgrade --install` installs or updates a release named `monitoring`.
`--namespace` chooses its Kubernetes namespace, `--create-namespace` creates
that namespace, and `--kube-context` makes sure the commands use the separate
ReleaseGuard cluster.

After the pods are ready, enable the optional monitor in
`releaseguard-gitops/helm/releaseguard/values.yaml`:

```yaml
serviceMonitor:
  enabled: true
  labels:
    release: monitoring
```

Commit that values change to the GitOps repository. Then create a Grafana
dashboard panel using `releaseguard_http_requests_total`. If Grafana's service
name differs, list services with
`kubectl --context kind-releaseguard get services --namespace monitoring`.
Use `kubectl port-forward` to open the Grafana page only on your computer.
Review memory use before installing: Prometheus and Grafana add workloads.
