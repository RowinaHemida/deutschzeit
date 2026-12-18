# Deutschzeit — v0.1.0 working core
**Learn German. Remember More. Grow Every Day.**

This is a runnable, multi-user learning application, not a static mockup. It is a starter implementation, not the complete A1–C1 course or a publicly hosted service.

## Run locally (Python 3.11+)

```sh
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python run.py
```

Open http://127.0.0.1:8000 in your browser. Create an account using a unique email and a password of at least ten characters. No email is sent. Complete onboarding to start. The database is created automatically at `data/deutschzeit.sqlite3`. Do not share that database file with others. Keep the server running while using the app.

For Rona's personal setup, select A2.1 → C1.2, previous A1 experience, difficulty forgetting previously studied material, visual and practical style, your preferred language mode, your daily study time and Goethe goal. Enter robotics, engineering, aviation, technology, UI/UX design, travel, cooking, everyday German life and Ausbildung as your interests. The app prioritizes the robotics-themed Perfekt lesson for a learner at A2.1 whose interests include robotics or engineering. This selection is stored in your own account; it is deliberately not preloaded into public client code. Other preferences are saved, but not all yet influence adaptive recommendations.

## What is implemented
- FastAPI API and persistent SQLite (foreign keys, WAL); independent accounts with salted scrypt password hashing, hashed opaque session tokens, HttpOnly SameSite cookies, CSRF checks, parameterized SQL, per-account database queries, rate limiting, JSON validation, export, account deletion.
- One-question onboarding, editable settings, three explanation modes with separate RTL Arabic, desktop sidebar/mobile bottom navigation, light/dark themes.
- 9 original starter lessons: four A1 revision lessons and five A2.1 lessons. 15 microsteps per lesson; server-saved position; three correct exercise attempts required to mark completion. Revisiting completed lessons is allowed.
- 24 illustrated vocabulary records with article, plural, English/Egyptian Arabic meanings, three tense examples, pronunciation via device TTS, favorites, and spaced-repetition ratings. Original dimensional SVG illustrations, not photorealistic 3D renders.
- 27 original graded questions; multiple choice, typed blanks, progressive hints, answer explanations, sentence block ordering, German special-character keyboard; short starter diagnostic (not a placement certification). Feedback is rule-authored, not AI-generated.
- Daily revision, repeated mistakes, SM-2-based scheduler: standard ease formula and 1/6-day steps, 10-minute lapse review, first easy review at 3 days, cap 365 days, no repeated same-day interval inflation. Records per item, including grammar and exercise IDs; reviewing questions updates both. Mastery threshold = at least 3 successful distinct UTC days in current successful run and 3 repetitions. This is a transparent operational definition, not a calibrated retention probability. Review history and response time are exported. Due sessions cap at 10 items to avoid overload.
- Personalized dashboard, suggested study-duration plan (5/10/15/30/60/custom), small-step mode, XP, weekly activity chart, real exercise accuracy, study-time estimates, learning milestones, and A1–C1 roadmap with unavailable material clearly marked.
- Listening with optional transcript and normal/slow device speech synthesis; speaking prompts and local microphone record/playback on compatible browsers; writing prompts and private saved notes.
- Text file import/preview/edit (saved as private notes, not automatically converted into structured exercises).
- Goethe reference center with adult module durations and official links. The original short practice is not an official mock, and readiness scores are not fabricated.
- Optional server-side OpenAI Responses API integration for Lumi, with explicit disabled state when credentials are missing. No API key in the browser. AI answers are not persisted by this app. Messages are sent to the configured provider only when requested.

## Configuration
Environment variables (set before starting):

| Variable | Default | Purpose |
|---|---|---|
| HOST | 127.0.0.1 | Bind address |
| PORT | 8000 | Listen port |
| DEUTSCHZEIT_DB | data/deutschzeit.sqlite3 | Database location (persistent volume for deployment) |
| COOKIE_SECURE | 0 | Set to 1 behind HTTPS in production |
| PUBLIC_ORIGIN | request origin | Set to exact HTTPS public origin behind a proxy |
| OPENAI_API_KEY | unset | Optional server API key |
| OPENAI_MODEL | unset | Optional model ID available to your account |

Do not commit real credentials. Set the two AI variables using your hosting provider's secret manager; no live AI credentials or provider call were tested here. Model availability, provider costs, and privacy requirements depend on your account. The tutor is a single-turn service; full multi-turn tutoring is planned.

## Deployment / sharing
The app is not hosted yet. Run it locally first. For other learners to log in from their devices, deploy this same backend behind HTTPS with a persistent disk and configure `PUBLIC_ORIGIN` and `COOKIE_SECURE=1`. A single-server SQLite architecture is suitable for a modest pilot; use PostgreSQL/migrations, operational monitoring and tested backups before high-concurrency public use. Do not use ephemeral hosting storage. Cross-device state is available when devices log in to the same deployed instance; no offline sync or live push is provided. For microphone recording, use HTTPS or localhost. A reverse proxy must enforce request limits (including chunked requests) and TLS. Review dependency security, privacy notice, verified-email ownership/recovery and authentication/authorization controls before public release. No production security audit has been performed. The optional Dockerfile provides a container starting point, not a deployment service.

## Official exam references (checked 18 December 2026)
Goethe-Institut official adult exam pages: [A1](https://www.goethe.de/ins/de/en/prf/gzsd1.cfm), [A2](https://www.goethe.de/ins/de/en/prf/gzsd2.cfm), [B1](https://www.goethe.de/ins/de/en/prf/gzb1.cfm), [B2](https://www.goethe.de/ins/de/en/prf/gzb2.cfm), [C1](https://www.goethe.de/ins/de/en/prf/gzc1.cfm), [official exam training](https://www.goethe.de/en/spr/prf/ueb.html). Reading/listening/writing/speaking approximate minutes: A1 25/20/20/15, A2 30/30/30/15, B1 65/40/60/15, B2 65/40/75/15, C1 65/40/75/20. See current terms for scoring and preparation arrangements. Official scoring rules and full task specifications were not implemented or independently verified in this version. Independent learning tool; no affiliation or certification.

## Tests
```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q tests/test_core.py
node --check static/app.js
# optional full browser smoke test: install Chromium and set CHROMIUM_PATH as needed
python tests/browser_check.py
```
Backend test suite passed (2 integration tests covering many assertions): unauthenticated access, account creation, CSRF, profile validation, server-side grading, lesson completion gate, scheduling, favorites, notes, cross-user data isolation, logout/login, export, deletion, disabled AI behavior, and origin checks. JavaScript syntax check passed. Browser automation was attempted but Chromium navigation was blocked by environment policy (`ERR_BLOCKED_BY_ADMINISTRATOR`). Browser rendering, microphone/TTS playback, full responsive layout, and live AI calls remain unverified. The included smoke test is intended to exercise the UI locally, and may need adjustments after execution on a permitted browser.

## Remaining scope
Phase 1 hardening: full A1/A2.1 curriculum, richer example variants, all requested exercise types, full accessibility and browser testing, session timers and robust recovery, password recovery/Google OAuth/verified email, photo upload, adaptive lesson personalization across all interests, permanent achievements, real placement assessment, a formal mastery/retention model, production deployment and security review.

Phase 2: private PDF/DOCX/image upload, parsing/OCR, content preview and structured lesson generation, advanced tutor (multi-turn and grounded content), speaking transcription/feedback, writing correction, full adaptive daily planning, additional practice types.

Phase 3: full A2.2–C1 curriculum, CEFR curriculum review, original module-specific and timed Goethe mocks with scoring rubrics, validated readiness estimates, complete illustrated Germany journey, advanced charts and retention analytics, polished true 3D render collection.

## Source layout
`app.py` backend, `curriculum.py` authored seed curriculum, `static/index.html` app shell, `static/style.css` responsive design system, `static/app.js` client, `static/art/` original SVG assets, `make_art.py` regenerates illustrations, `tests/` regression checks. `run.py` starts the local server. No personal user database is included.
