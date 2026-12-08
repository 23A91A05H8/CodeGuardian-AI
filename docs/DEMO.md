
# Demo Script (5–7 minutes)

1. **Landing page** — show the CodeGuardian AI hero, feature icons, and the "Analyze Code" CTA.

2. **Sign up** — create a demo account (`demo@codeguardian.ai` / `Demo1234`). Use a password that satisfies the application's validation rules.

3. **Analyzer — Explain Code**
   - Paste a small Python or JavaScript function.
   - Select **Explain Code** → Analyze.
   - Walk through the purpose / logic flow / dependencies / potential problems output and the quality-score ring.

4. **Analyzer — Security Scan**
   - Paste a snippet with a string-concatenated SQL query or a hardcoded API key.
   - Select **Security Scan** → Analyze.
   - Point out severity badges (critical/high/medium/low) and the overall risk summary.

5. **Analyzer — Generate Tests**
   - Use the same snippet or another suitable example.
   - Select **Generate Tests** → Analyze.
   - Show the generated test file (Jest/PyTest depending on detected language).

6. **Dashboard**
   - Show total analyses, security issues found, average quality score, and the recent quality-score bar chart.

7. **History**
   - Open History and click into a past report to show the saved full result via `GET /report/:id`.

8. **Wrap-up**
   - Explain that the AI service uses the Google Gemini API for live analysis when `GEMINI_API_KEY` and `GEMINI_MODEL` are configured.
   - If Gemini credentials are missing or the service cannot return a usable response, the application can use its built-in heuristic mock-mode fallback.
   - The report's demo-mode indicator helps distinguish fallback results from live Gemini analysis.
