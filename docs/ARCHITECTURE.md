
# Architecture

## Overview

CodeGuardian AI is composed of three independently deployable services plus a database:

```text
                 USER
                  |
          React Frontend (Vite + TS + Tailwind, port 5173)
                  |  REST (JSON, JWT bearer)
             Express API (Node + TS, port 5000)
                  |
        -------------------
        |                 |
    MongoDB          AI Service (FastAPI, Python, port 8000)
   (Users,                |
   Analyses)         Google Gemini API
```

## Components

### 1. Frontend (`/frontend`)

- **Stack:** React 18, TypeScript, Vite, Tailwind CSS, Framer Motion, Recharts, Lucide icons.
- **Responsibilities:** authentication UI, code editor / file upload, analysis-type selection, rendering structured AI reports, dashboard visualizations, history browsing.
- **State:** React Context for auth (JWT stored in `localStorage`); component-local state elsewhere. No Redux needed at this scale.

### 2. Backend (`/backend`)

- **Stack:** Node.js, Express, TypeScript, Mongoose (MongoDB), JWT, Multer.
- **Responsibilities:**
  - User registration/login (bcrypt-hashed passwords, JWT issuance).
  - Receiving analysis requests, forwarding them to the AI Service, and persisting results + quality scores to MongoDB (`AnalysisHistory`).
  - Serving history and dashboard aggregate stats per authenticated user.
- **Why a separate layer instead of calling the Google Gemini API directly from the frontend?** Keeps API credentials server-side, allows persistence/auditing of every analysis, and lets the AI service be swapped or scaled independently.

### 3. AI Service (`/ai-service`)

- **Stack:** Python, FastAPI, `google-genai` SDK.
- **Responsibilities:** builds the correct prompt for each analysis module (explain / bugs / security / refactor / tests / docs), calls the Google Gemini API, parses the JSON response, and computes a heuristic code-quality score.
- **Mock mode:** if `GEMINI_API_KEY` is missing, or Gemini cannot provide a usable response, the service can fall back to deterministic heuristic analyzers (see `services/analyzer.py`) so the product remains demoable. The response includes `"mock_mode": true` when the heuristic fallback is used, allowing the frontend to display the demo-mode indicator. Configure `GEMINI_API_KEY` and `GEMINI_MODEL` in the AI service environment for live Gemini analysis.

### 4. Database (MongoDB)

Collections:

- **Users** — account credentials (hashed) and profile info.
- **AnalysisHistory** (`Analysis` model) — every analysis run: code, type, language, structured result JSON, quality score, timestamps.
- **Projects** *(reserved for future multi-file project analysis)*.
- **CodeReports** *(the `result` field on `Analysis` currently serves this role; can be split into its own collection if reports grow large)*.

## Data Flow (single analysis request)

1. User pastes/uploads code and picks an analysis type in the **Analyzer** page.
2. Frontend calls `POST /api/analyze` with `{ code, language, filename, analysisType }` and a JWT bearer token.
3. Backend validates the token, maps `analysisType` to the right AI-service endpoint, and forwards the request.
4. AI service detects the language (if not provided), builds the module-specific prompt, and calls the Google Gemini API — or uses the heuristic fallback if live Gemini analysis is unavailable or returns an unusable response.
5. AI service parses the model's JSON response into a typed schema, computes a quality score, and returns the result.
6. Backend saves an `Analysis` document and returns it to the frontend.
7. Frontend renders the structured result via `ReportCard` and `ScoreChart`.

## Security Notes

- Passwords are hashed with bcrypt; JWTs expire after 7 days.
- CORS is restricted to `CLIENT_URL` in production.
- All analysis endpoints require a valid JWT.
- Gemini API credentials belong only in the AI service's environment; never expose them in frontend code or commit them to the repository.
- Uploaded files are read into memory and deleted from disk immediately after use.
