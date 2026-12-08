# 🚀 CodeGuardian AI

**Your intelligent AI partner for understanding, reviewing, and
improving codebases.**

CodeGuardian AI is a full-stack, AI-powered developer assistant. Paste
or upload code and get structured insights, including plain-English
explanations, bug detection, security scanning, refactoring suggestions,
auto-generated tests, and documentation. The Python AI service uses the
**Google Gemini API** for live AI-powered analysis.

------------------------------------------------------------------------

## ✨ Features

  -----------------------------------------------------------------------
  Module                              What it does
  ----------------------------------- -----------------------------------
  🧠 Code Explanation                 Explains purpose, logic flow,
                                      dependencies, and potential
                                      problems

  🐞 Bug Detection                    Identifies logical bugs, runtime
                                      errors, edge cases, and performance
                                      issues

  🔒 Security Analysis                Checks for injection risks,
                                      authentication issues, data leaks,
                                      and unsafe practices, with severity
                                      levels

  🛠️ Refactoring Suggestions          Suggests cleaner, more maintainable
                                      rewrites with explanations

  🧪 Test Case Generation             Generates unit tests for submitted
                                      code

  📄 Documentation Generation         Generates docstrings and
                                      README-style documentation

  📊 Dashboard                        Displays quality-score trends,
                                      issue-severity breakdowns, and
                                      analysis history

  🔐 Authentication                   Supports JWT-based registration and
                                      login, with per-user analysis
                                      history
  -----------------------------------------------------------------------

## 🏗️ Architecture

``` text
                         USER
                           |
       React Frontend (Vite + TypeScript + Tailwind)
                           |
             Express API (Node.js + TypeScript + JWT)
                           |
                  -------------------
                  |                 |
               MongoDB          AI Service
             (Users,             (FastAPI, Python)
             Analyses,                 |
             Projects,          Google Gemini API
             Reports)                   |
                                  Gemini Model
```

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the detailed
architecture and [`docs/API.md`](docs/API.md) for the API reference.

## 📂 Repository Structure

``` text
CodeGuardian-AI/
├── frontend/        React + TypeScript + Tailwind dashboard
├── backend/         Node.js + Express + TypeScript API + MongoDB
├── ai-service/      Python + FastAPI + Google Gemini integration
├── docs/            Architecture, API, demo script, and development notes
├── bob_sessions/    AI-assisted development session notes
└── docker-compose.yml
```

## 🚀 Quick Start

### Option A --- Docker (recommended)

``` bash
cp backend/.env.example backend/.env
cp ai-service/.env.example ai-service/.env
docker compose up --build
```

Before starting the AI service, configure `GEMINI_API_KEY` in
`ai-service/.env` or in the environment used by the AI-service
container. Set `GEMINI_MODEL` to the model you intend to use. Do not
commit your real `.env` file or API key.

-   Frontend → `http://localhost:5173`
-   Backend API → `http://localhost:5000`
-   AI Service → `http://localhost:8000`
-   MongoDB → `localhost:27017`

### Option B --- Run locally (no Docker)

**1. MongoDB** --- Run a local MongoDB instance or use MongoDB Atlas,
and set `MONGO_URI` accordingly in `backend/.env`.

**2. AI Service**

``` bash
cd ai-service
python -m venv venv

# Windows PowerShell:
.\venv\Scripts\Activate.ps1

# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

Create `ai-service/.env` from `ai-service/.env.example` and configure
the Gemini variables shown below. Then start the service:

``` bash
uvicorn main:app --reload --port 8000
```

**3. Backend**

``` bash
cd backend
npm install
```

Create `backend/.env` from `backend/.env.example`, configure the
required values, and run:

``` bash
npm run dev
```

**4. Frontend**

``` bash
cd frontend
npm install
npm run dev
```

## 🔑 Environment Variables

### `backend/.env`

``` env
PORT=5000
MONGO_URI=mongodb://localhost:27017/codeguardian
JWT_SECRET=your_secure_random_secret_here
AI_SERVICE_URL=http://localhost:8000
CLIENT_URL=http://localhost:5173
```

### `ai-service/.env`

``` env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

-   `GEMINI_API_KEY` --- Your Google Gemini API key. Keep it private;
    never commit it to Git or expose it in frontend code.
-   `GEMINI_MODEL` --- The Gemini model name used by the AI service. The
    value above matches the current project configuration.

If the Gemini credentials are missing or the Gemini service cannot
provide a usable response, the AI service may fall back to its built-in
heuristic/demo analyzer. Check the service logs and the analysis
response's demo-mode information when troubleshooting.

## 🛠️ Troubleshooting

  ------------------------------------------------------------------------
  Symptom in the Analyzer             Possible cause and fix
  ----------------------------------- ------------------------------------
  **Cannot reach the backend**        Confirm the backend is running.
                                      Check
                                      `http://localhost:5000/api/health`
                                      and make sure `CLIENT_URL` in
                                      `backend/.env` matches the browser
                                      URL. In Docker, confirm the
                                      frontend's `VITE_API_URL` points to
                                      the backend address reachable by the
                                      browser, such as
                                      `http://localhost:5000/api`.

  **Cannot reach the AI analysis      Start the AI service with
  service (503)**                     `uvicorn main:app --port 8000` and
                                      check `AI_SERVICE_URL` in
                                      `backend/.env`.

  **Demo Mode appears in the report** The AI service may be missing Gemini
                                      credentials, may be unable to
                                      authenticate, may be experiencing a
                                      temporary provider error, or may
                                      have received an unusable response.
                                      Check `GEMINI_API_KEY`,
                                      `GEMINI_MODEL`, and the AI-service
                                      logs.

  **Gemini authentication or API-key  Verify that `GEMINI_API_KEY` is
  error**                             correctly configured in the
                                      AI-service environment. Do not paste
                                      the key into logs, source code, or
                                      public issue reports.

  **Gemini model unavailable or       Verify that `GEMINI_MODEL` names a
  unsupported**                       model available to your Gemini API
                                      project.

  **Temporary Gemini service error or Provider availability and quotas can
  rate limit**                        vary. Check the error in the
                                      AI-service logs and retry after a
                                      short wait if the error is
                                      temporary.

  **Rate limit exceeded**             The backend's AI-analysis rate limit
                                      defaults to 30 analyses per 15
                                      minutes per user. Tune
                                      `RATE_LIMIT_MAX_AI` and
                                      `RATE_LIMIT_WINDOW_MS` in
                                      `backend/.env` if appropriate.

  **Registration fails with a         Passwords must contain at least 8
  validation message**                characters, including at least one
                                      letter and one number.
  ------------------------------------------------------------------------

Check the whole stack using `GET http://localhost:5000/api/health`. The
endpoint reports the database and AI-service health. Use the AI-service
logs and analysis response to determine whether live Gemini analysis or
demo fallback is being used.

## ✅ Running the Tests

``` bash
cd ai-service
pip install pytest httpx
pytest

cd backend
npm test
```

The backend tests require a reachable MongoDB instance. Run the tests
from the appropriate project directories.

## 🧪 Demo Script

See [`docs/DEMO.md`](docs/DEMO.md) for a step-by-step walkthrough for a
live demonstration or video.

## 📄 License

MIT --- see [`LICENSE`](LICENSE).
