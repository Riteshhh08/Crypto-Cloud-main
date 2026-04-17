# Crypto Cloud Flask Service

This repository contains a small Flask-based web service that exposes a login flow, product catalog, order form, and an external service integration page. The project is now set up for local development, test execution, and containerized runtime with a few production-minded defaults.

## Current Project Structure

```text
.
├── app.py
├── config.py
├── Dockerfile
├── Makefile
├── requirements.txt
├── static/
├── templates/
└── tests/
```

## What Changed

- Added an application factory so the service can be imported cleanly by tests and WSGI servers.
- Moved configuration to environment variables through `config.py`.
- Removed unused runtime imports and added validation, session-backed route protection, logging, and a `/healthz` endpoint.
- Added a focused `pytest` suite for the core user flows.
- Hardened Docker usage for local and deployment scenarios.
- Added `.env.example`, `.dockerignore`, and a practical `Makefile`.

## Local Development

1. Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy the example environment file if you want to override defaults:

```bash
cp .env.example .env
```

4. Run the service:

```bash
python app.py
```

The app listens on `http://127.0.0.1:5000` by default.

Default local credentials:

- Username: `admin`
- Password: `password123`

## Useful Commands

```bash
make install
make run
make test
make coverage
```

## Testing

Run the test suite:

```bash
pytest
```

Run coverage:

```bash
make coverage
```

## Docker

Build the image:

```bash
docker build -t crypto-cloud:local .
```

Run the container:

```bash
docker run --rm -p 5000:5000 --env-file .env crypto-cloud:local
```

The container starts the service with Gunicorn on port `5000`.

## Configuration

The service supports these environment variables:

- `SECRET_KEY`: Flask session secret.
- `APP_USERNAME`: Login username.
- `APP_PASSWORD`: Login password.
- `EXTERNAL_SERVICE_BASE_URL`: Base URL used by the external service template.
- `LOG_LEVEL`: Logging level such as `INFO` or `DEBUG`.
- `FLASK_DEBUG`: Enables Flask debug mode when set to `true`.
- `PORT`: Local runtime port.

## AWS Deployment Notes

There are no `appspec.yml` or `buildspec.yml` files in the current repository, so AWS deployment orchestration is not yet fully codified here. The container image and health endpoint are now in a good state for ECS, App Runner, or a CI/CD pipeline, but CodeBuild and CodeDeploy specs should be added only once the exact AWS target is confirmed.
