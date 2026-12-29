# Lab 10 – Docker, GitHub Actions and Railway

CSE343 Web Development – Lab 10
Abdelrahman Emad Fawzy – 24P0026

The Mini Twitter API from Lab 9 (Express + MongoDB), now running in Docker and tested by GitHub Actions on every push.

**Live on Railway:** [React frontend](https://frontend-production-e9082c47.up.railway.app) · [Backend health check](https://cse343-web-labs-production.up.railway.app/api/health)

## Files

| File | Purpose |
|---|---|
| `app.js` | Builds the Express app (routes and models) and exports it |
| `server.js` | Reads `PORT` and `MONGO_URI`, starts the server, connects to MongoDB |
| `app.test.js` | Tests `GET /api/health` with Jest and Supertest |
| `Dockerfile` | Builds the backend image |
| `Lab10_Report.pdf` | Lab report with screenshots |
| `client/` | Bonus: React frontend (Vite), served by Caddy |
| `compose.yaml` | Runs the frontend, backend and MongoDB together |
| `../.github/workflows/ci.yml` | CI: install, test, build the image, run it alone and with Compose |

All commands below are run inside the `Lab10` folder.

## Run with Docker Compose (frontend + backend + MongoDB)

```bash
docker compose up --build
```

React frontend: `http://localhost:8080` · API: `http://localhost:5000/api/health` · Demo page: `http://localhost:5000/posts.html`

## Run only the backend

Copy `.env.example` to `.env`, then:

```bash
docker build -t first-time .
docker run --env-file .env -p 5000:5000 first-time
```

## Test

```bash
npm install
npm test
```

## Environment variables

| Variable | Meaning | Default |
|---|---|---|
| `PORT` | Port the server listens on | `5000` |
| `MONGO_URI` | MongoDB connection string | `mongodb://127.0.0.1:27017/lab10` |
| `CLIENT_URL` | Frontend address allowed by CORS | any origin |
| `VITE_API_URL` | Backend address, set when the frontend is built | – |

## Deploy on Railway

1. New Project → Deploy from GitHub repo → `CSE343-Web-Labs`, then Settings → Root Directory = `/Lab10`
2. + New → Database → MongoDB
3. Backend → Variables → `MONGO_URI=${{MongoDB.MONGO_URL}}`
4. Backend → Settings → Networking → Generate Domain
5. Backend → Settings → turn on **Wait for CI**
6. Frontend: add a second service from the same repo with Root Directory `/Lab10/client`, set `VITE_API_URL` to the backend URL, and generate a domain
7. Backend → Variables → `CLIENT_URL` = the frontend URL
