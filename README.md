# OpsNavigator

OpsNavigator is an AI-powered operational troubleshooting assistant for support engineers. It diagnoses API and application issues using local demo data that simulates Splunk logs, Markdown runbooks, and historical incident records.

## Features

- React + Vite dashboard with dark mode
- FastAPI backend with structured troubleshooting endpoint
- ChromaDB vector search over runbooks and incident history
- OpenAI integration through environment variables
- Local fallback response generation when no OpenAI key is configured
- 240 generated API Gateway and application log entries
- 9 Markdown runbooks
- 25 historical incident records
- Incident statistics, trend chart, and matched log viewer

## Project Structure

```text
opsnavigator/
  frontend/
  backend/
  data/
    logs/
    runbooks/
    incidents/
```

## Quick Start With Docker

The easiest way to run the full app is Docker Compose:

```bash
cd opsnavigator
cp .env.example .env
docker compose -f docker-compose.ec2.yml up --build
```

Then open:

```text
http://localhost
```

The default `.env.example` uses `USE_OPENAI=local`, so the app works without an OpenAI key. To enable OpenAI-backed responses, set `OPENAI_API_KEY` and change `USE_OPENAI=auto`.

Stop the app:

```bash
docker compose -f docker-compose.ec2.yml down
```

## Local Development

Start the backend:

```bash
cd opsnavigator
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cp backend/.env.example backend/.env
python backend/scripts/generate_sample_data.py
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend health check:

```bash
curl http://localhost:8000/health
```

Start the frontend in a second terminal:

```bash
cd opsnavigator/frontend
npm install
npm run dev
```

Then open:

```text
http://localhost:5173
```

## Publishing To GitHub

This project is ready to publish as a normal Git repository. Local environment files, virtual environments, ChromaDB data, Python caches, and frontend build artifacts are ignored by `.gitignore`.

```bash
cd opsnavigator
git init
git add .
git commit -m "Initial OpsNavigator app"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/opsnavigator.git
git push -u origin main
```

Before pushing, confirm you did not add real secrets:

```bash
git status --short
git diff --cached -- . ':!data'
```

## AWS EC2 + ALB Deployment

This repo is packaged for a simple EC2 deployment behind an Application Load Balancer:

- ALB listener: HTTP `80` or HTTPS `443`
- Target group protocol: HTTP
- Target group port: `80`
- Health check path: `/health`
- EC2 security group inbound: allow `80` from the ALB security group
- ALB security group inbound: allow `80` or `443` from your users

On the EC2 instance, install Docker and the Compose plugin, then copy or clone this repo.

```bash
cd opsnavigator
cp .env.example .env
```

For a no-key demo, keep:

```bash
USE_OPENAI=local
```

For OpenAI-backed answers and embeddings, set:

```bash
OPENAI_API_KEY=sk-your-key
USE_OPENAI=auto
```

Build and run:

```bash
docker compose -f docker-compose.ec2.yml up --build -d
```

Validate on the EC2 host:

```bash
curl http://localhost/health
curl http://localhost/api/stats
```

Open the ALB DNS name in a browser after the target group reports healthy.

Stop the app:

```bash
docker compose -f docker-compose.ec2.yml down
```

### Container Layout

The deployment uses two containers:

- `frontend`: Nginx serves the Vite production build on port `80`.
- `backend`: FastAPI runs on internal port `8000`; Nginx proxies `/api/*` and `/health`.

ChromaDB persists in the Docker volume `chroma-data`.

## Environment Variables

Copy `backend/.env.example` to `backend/.env`.

```bash
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
USE_OPENAI=auto
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
CHROMA_DB_DIR=./backend/.chroma
```

Set `USE_OPENAI=local` to force the deterministic local fallback. Leave `USE_OPENAI=auto` to use OpenAI when `OPENAI_API_KEY` is present.

## API

POST `/api/troubleshoot`

```json
{
  "error_message": "504 timeout while calling payments-api",
  "api_name": "payments-api",
  "correlation_id": "corr-demo-timeout",
  "environment": "Prod"
}
```

Response:

```json
{
  "root_cause": "...",
  "evidence": ["...", "..."],
  "resolution_steps": ["...", "..."],
  "matched_runbook": "...",
  "similar_incidents": ["INC-1001", "INC-1007"],
  "confidence": "High",
  "matched_logs": []
}
```

## Demo Queries

- `401 OAuth token expired` with `identity-api` and `corr-demo-auth`
- `database connection pool exhausted` with `orders-api` and `corr-demo-db`
- `504 timeout while calling payments-api` with `payments-api` and `corr-demo-timeout`
