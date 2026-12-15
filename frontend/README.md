# Synq Dashboard (optional)

React + TypeScript + Vite interface for the Python API.

## Start
```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```
Set `VITE_API_URL` to the backend origin. In the dashboard choose **Connect API** and enter an Operations or Finance reader bearer token generated for your environment.

The dashboard's summary/activity widgets are illustrative fixture views; the **Ask Synq** workflow sends a real authenticated `POST /answers` request and renders the API's status and exact citations. It never elevates permissions: visibility is enforced by the backend. The feed selector is a UI placeholder, not a live upload implementation; run the root-level replay command for the authoritative fixture replay.
