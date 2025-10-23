# Job Aggregator 🎯

A modern job aggregation platform built with FastAPI and Streamlit that collects, processes, and displays job listings from multiple sources. Features real-time notifications through WhatsApp and Telegram integrations.

## 🚀 Features

- **FastAPI Backend**: High-performance REST API for job data management
- **Interactive Dashboard**: Built with Streamlit for easy job browsing and filtering
- **Multi-Channel Integration**: Support for WhatsApp and Telegram notifications
- **MongoDB Storage**: Scalable data persistence with MongoDB
- **Real-time Updates**: Instant job notifications through webhooks
- **Modern Architecture**: Modular design with separate ingestion, parsing, and distribution components

## 🔗 Quick Links (Testing)
- WhatsApp Channel 1: https://whatsapp.com/channel/0029Va6I79K60eBfQ92DwH0W
- WhatsApp Channel 2: https://whatsapp.com/channel/0029VaITGBX3AzNRgmw8YF3T
- WhatsApp Channel 3: https://whatsapp.com/channel/0029VaMEPPU89incD3YzsI3R

## Prerequisites
- Python 3.9+ installed and on PATH
- pip
- (Optional) MongoDB running on `localhost:27017` if you want to see real job data in the dashboard

Note: Installing everything in `requirements.txt` may attempt to build compiled wheels (spaCy/blis) which require Microsoft C++ Build Tools on Windows. If you don't need the full NLP stack right now, you can install only the runtime components below.

## Install minimal runtime deps
Open PowerShell in the project root (`C:\job-aggregator`) and run:

```powershell
python -m pip install --upgrade pip
python -m pip install fastapi uvicorn streamlit
```

If you need the full `requirements.txt` later, install Visual C++ Build Tools or use WSL / Docker, then:

```powershell
python -m pip install -r requirements.txt
```

## Run the API (FastAPI / Uvicorn)
Start the API (reads `API_HOST` and `API_PORT` from `config.py` / .env):

```powershell
cd C:\job-aggregator
# run with uvicorn
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Health check (should return JSON `{ "status": "healthy" }`):

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

## Run the dashboard (Streamlit)
Start the Streamlit dashboard (default port 8501):

```powershell
cd C:\job-aggregator
python -m streamlit run dashboard/app.py --server.port 8501 --server.headless true
```

Open in your browser: http://127.0.0.1:8501

If MongoDB is not running, the dashboard will show a warning and display no jobs. To see real data, start MongoDB (see troubleshooting below).

## Troubleshooting

- MongoDB connection refused (ServerSelectionTimeoutError):

  - Cause: `storage.db.DatabaseManager` expects MongoDB at `mongodb://localhost:27017` by default. If MongoDB isn't running, the dashboard will now catch the error and show a warning, but you won't see job data.
  - Fix (Windows):

    - If you installed MongoDB Community: start the MongoDB service

      ```powershell
      # run as admin if required
      net start MongoDB
      ```

    - Or run MongoDB via Docker (if you have Docker Desktop):

      ```powershell
      docker run -d -p 27017:27017 --name mongodb mongo:6
      ```

    - Or update `MONGODB_URI` in your `.env` / environment to point to a reachable MongoDB instance.

- pip install fails building blis/spaCy (MSVC build error):

  - On Windows you'll need Microsoft C++ Build Tools. Install from:
    https://visualstudio.microsoft.com/visual-cpp-build-tools/

  - Alternatively, run the app with only the minimal runtime deps (see 'Install minimal runtime deps').

## Files changed by me
- `dashboard/app.py` — added WhatsApp channels UI and error handling for DB connection; fixed several syntax/indentation issues.
- `README.md` — this file (run instructions, troubleshooting, WhatsApp links)

If you want, I can:
- Start/stop the Streamlit process here and confirm the dashboard is reachable, or
- Add a small FastAPI JSON endpoint that returns the three WhatsApp channels for automated checks, or
- Improve the dashboard UI (icons, copy, link buttons).

Tell me which of those you'd like next.

## Webhook authentication
If you set `WHATSAPP_WEBHOOK_SECRET` in your environment (or `.env`) the webhook will require the header `X-Webhook-Token: <secret>` on POST requests.

Example test POST with header (PowerShell):

```powershell
$body = @{ channel_id = '0029Va6I79K60eBfQ92DwH0W'; sender = '+123456789'; message = 'Test message'; timestamp = '2025-10-12T12:34:56Z' } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/whatsapp/webhook -Body $body -ContentType 'application/json' -Headers @{ 'X-Webhook-Token' = '<your_secret_here>' }

More examples (curl / Postman):

curl (Linux/macOS / WSL):

```bash
curl -X POST http://127.0.0.1:8000/whatsapp/webhook \
  -H 'Content-Type: application/json' \
  -H 'X-Webhook-Token: <your_secret_here>' \
  -d '{"channel_id":"0029Va6I79K60eBfQ92DwH0W","sender":"+123456789","message":"Hello from curl","timestamp":"2025-10-12T12:34:56Z"}'
```

Postman: create a POST request to `http://127.0.0.1:8000/whatsapp/webhook`, set header `Content-Type: application/json` and optionally `X-Webhook-Token`, then send JSON body as above.
```

