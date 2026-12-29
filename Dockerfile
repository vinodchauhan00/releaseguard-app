FROM python:3.14-slim

LABEL org.opencontainers.image.source="https://github.com/vinodchauhan00/releaseguard-app"

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
# Upgrade active setuptools; Trivy may still report the base-layer version.
RUN python -m pip install --no-cache-dir -r requirements.txt "setuptools>=84.1.0"

COPY app ./app

USER 10001:10001

EXPOSE 5000

CMD ["python", "-m", "flask", "--app", "app:create_app", "run", "--host=0.0.0.0", "--port=5000"]
