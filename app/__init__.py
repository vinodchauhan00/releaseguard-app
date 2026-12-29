from flask import Flask, Response, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

HTTP_REQUESTS = Counter(
    "releaseguard_http_requests",
    "Total HTTP requests handled by ReleaseGuard.",
    ["method", "endpoint", "status"],
)


def create_app() -> Flask:
    app = Flask(__name__)

    @app.get("/health")
    def health() -> tuple[dict[str, str], int]:
        return {"status": "healthy"}, 200

    @app.after_request
    def record_request(response: Response) -> Response:
        if request.endpoint != "metrics":
            HTTP_REQUESTS.labels(
                request.method,
                request.endpoint or "unknown",
                str(response.status_code),
            ).inc()
        return response

    @app.get("/metrics")
    def metrics() -> Response:
        return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

    return app
