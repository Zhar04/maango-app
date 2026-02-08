# Maango Language Assessment Platform — Full-Stack Architecture

## 1. Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                          CLIENT (Browser)                           │
│  ┌───────────────────────────────────────────────────────────────┐  │
│  │                    React 18 + Vite + TailwindCSS              │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────────┐  │  │
│  │  │Dashboard │  │ Lessons  │  │Assessment│  │  AI Study   │  │  │
│  │  │  View    │  │  CRUD    │  │  Engine  │  │  Plan View  │  │  │
│  │  └────┬─────┘  └────┬─────┘  └────┬─────┘  └──────┬──────┘  │  │
│  │       └──────────────┴─────────────┴───────────────┘         │  │
│  │                        API Service Layer                      │  │
│  │              (axios + interceptors + retry logic)              │  │
│  └──────────────────────────┬────────────────────────────────────┘  │
└─────────────────────────────┼───────────────────────────────────────┘
                              │ HTTPS (JSON)
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        FASTAPI BACKEND                              │
│  ┌─────────────┐  ┌──────────────┐  ┌───────────────────────────┐  │
│  │   CORS /    │  │  Rate Limit  │  │   Auth Middleware          │  │
│  │  Security   │  │  Middleware   │  │   (JWT-ready)             │  │
│  │  Middleware  │  │  (slowapi)   │  │                           │  │
│  └──────┬──────┘  └──────┬───────┘  └────────────┬──────────────┘  │
│         └────────────────┴───────────────────────┘                  │
│                              │                                      │
│  ┌───────────────────────────┴──────────────────────────────────┐   │
│  │                      API Router Layer                         │   │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────────┐  │   │
│  │  │/lessons  │  │/assess   │  │/ai       │  │/auth        │  │   │
│  │  │          │  │          │  │          │  │(future)     │  │   │
│  │  └────┬─────┘  └────┬─────┘  └────┬─────┘  └─────────────┘  │   │
│  └───────┼──────────────┼────────────┼──────────────────────────┘   │
│          │              │            │                               │
│  ┌───────▼──────────────▼────┐  ┌───▼───────────────────────────┐  │
│  │     Service Layer         │  │    LLM Service                │  │
│  │  (business logic, CRUD)   │  │  ┌─────────┐  ┌───────────┐  │  │
│  │                           │  │  │ Claude  │  │  Gemini   │  │  │
│  │                           │  │  │ Adapter │  │  Adapter  │  │  │
│  └───────────┬───────────────┘  │  └─────────┘  └───────────┘  │  │
│              │                  │    Strategy Pattern            │  │
│  ┌───────────▼───────────────┐  └───────────────────────────────┘  │
│  │   Firebase Admin SDK      │                                     │
│  │   (Firestore DB)          │                                     │
│  └───────────────────────────┘                                     │
└─────────────────────────────────────────────────────────────────────┘
```

### Key Decisions

| Decision | Rationale |
|---|---|
| **FastAPI** backend | Async-native, auto OpenAPI docs, Pydantic validation, ideal for LLM streaming |
| **Firebase Admin SDK** on backend | Moves secrets server-side; client no longer exposes Firebase config |
| **Strategy pattern for LLM** | Swap Claude/Gemini without touching business logic |
| **React + Vite** | Fast HMR, tree-shaking, modern ESM bundling |
| **API service layer** | Single place for auth headers, retries, error transforms |

---

## 2. Frontend Folder Structure

```
frontend/
├── public/
│   └── assets/icons/          # favicon, PWA icons
├── src/
│   ├── api/
│   │   ├── client.ts          # axios instance, interceptors, retry
│   │   ├── lessons.ts         # lesson CRUD endpoints
│   │   ├── assessments.ts     # assessment endpoints
│   │   └── ai.ts              # LLM endpoints (feedback, study plan)
│   ├── components/
│   │   ├── layout/
│   │   │   ├── TopNav.tsx
│   │   │   ├── Sidebar.tsx
│   │   │   └── ConnectionStatus.tsx
│   │   ├── dashboard/
│   │   │   ├── Dashboard.tsx
│   │   │   ├── StatsGrid.tsx
│   │   │   └── QuickActions.tsx
│   │   ├── lessons/
│   │   │   ├── LessonsList.tsx
│   │   │   ├── LessonCard.tsx
│   │   │   └── LessonForm.tsx
│   │   ├── assessment/
│   │   │   ├── LevelSelector.tsx
│   │   │   ├── TestInterface.tsx
│   │   │   ├── QuestionRenderer.tsx
│   │   │   ├── SectionNav.tsx
│   │   │   └── ResultsView.tsx
│   │   ├── ai/
│   │   │   ├── StudyPlanGenerator.tsx
│   │   │   ├── WritingFeedback.tsx
│   │   │   └── AIFeedbackCard.tsx
│   │   └── ui/
│   │       ├── Button.tsx
│   │       ├── Notification.tsx
│   │       ├── LoadingSpinner.tsx
│   │       └── ScoreBadge.tsx
│   ├── hooks/
│   │   ├── useLessons.ts
│   │   ├── useAssessments.ts
│   │   ├── useNotification.ts
│   │   └── useSessionTimer.ts
│   ├── context/
│   │   ├── AppContext.tsx
│   │   └── NotificationContext.tsx
│   ├── pages/
│   │   ├── DashboardPage.tsx
│   │   ├── LessonsPage.tsx
│   │   ├── AssessmentPage.tsx
│   │   ├── HistoryPage.tsx
│   │   └── ResultsPage.tsx
│   ├── types/
│   │   └── index.ts
│   ├── utils/
│   │   ├── formatters.ts
│   │   ├── sanitize.ts
│   │   └── scoring.ts
│   ├── data/
│   │   └── testData.ts         # question banks per level/variant
│   ├── App.tsx
│   ├── main.tsx
│   └── index.css
├── .env                        # VITE_API_BASE_URL
├── vite.config.ts
├── tailwind.config.js
├── tsconfig.json
└── package.json
```

---

## 3. Backend Folder Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app, lifespan, middleware
│   ├── config.py               # Settings via pydantic-settings
│   ├── dependencies.py         # DI: get_db, get_llm_service, etc.
│   ├── middleware/
│   │   ├── __init__.py
│   │   ├── cors.py
│   │   ├── rate_limit.py
│   │   └── logging.py
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── lessons.py
│   │   ├── assessments.py
│   │   ├── ai.py               # LLM endpoints
│   │   └── health.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── lesson.py           # Pydantic models
│   │   ├── assessment.py
│   │   └── ai.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── lesson_service.py
│   │   ├── assessment_service.py
│   │   └── llm/
│   │       ├── __init__.py
│   │       ├── base.py         # Abstract LLM interface
│   │       ├── claude.py       # Claude/Anthropic adapter
│   │       ├── gemini.py       # Google Gemini adapter
│   │       └── factory.py      # LLM provider factory
│   ├── db/
│   │   ├── __init__.py
│   │   └── firebase.py         # Firebase Admin init
│   └── utils/
│       ├── __init__.py
│       ├── sanitize.py
│       └── prompts.py          # Prompt templates
├── tests/
│   ├── test_lessons.py
│   ├── test_assessments.py
│   └── test_ai.py
├── .env                        # secrets (never committed)
├── .env.example
├── requirements.txt
├── Dockerfile
└── docker-compose.yml
```

---

## 4–9. Full Implementation Code (see attached files)

---

## 7. Security Checklist

- [x] **API keys server-side only** — Firebase config, Gemini key, Claude key all in backend `.env`
- [x] **CORS whitelist** — Only allow known frontend origins
- [x] **Input validation** — Pydantic schemas reject malformed data at the boundary
- [x] **XSS prevention** — React auto-escapes JSX; DOMPurify for any raw HTML rendering
- [x] **Rate limiting** — slowapi on AI endpoints (10 req/min), general (100 req/min)
- [x] **No secrets in client** — Frontend calls `/api/ai/*`, backend holds keys
- [x] **HTTPS enforced** — TLS termination at reverse proxy (nginx/Cloudflare)
- [x] **SQL injection N/A** — Firestore is NoSQL; parameterized queries via Admin SDK
- [x] **Auth-ready** — JWT middleware stub; add Firebase Auth or OAuth2 when needed
- [x] **Content-Security-Policy headers** — via middleware
- [x] **Dependency auditing** — `pip audit`, `npm audit` in CI

---

## 8. Performance Checklist

- [x] **React lazy loading** — `React.lazy()` + `Suspense` for page-level code splitting
- [x] **Vite tree-shaking** — Dead code eliminated at build time
- [x] **Async backend** — All FastAPI handlers are `async def`; non-blocking I/O
- [x] **LLM streaming** — SSE endpoint for real-time AI response delivery
- [x] **Caching layer** — `lru_cache` for test data; Redis-ready for session/results
- [x] **Optimistic UI** — Lesson creates show instantly, reconcile on server response
- [x] **Debounced inputs** — Form validation doesn't fire on every keystroke
- [x] **Image optimization** — WebP favicons, lazy-loaded media in assessment
- [x] **Bundle analysis** — `vite-plugin-visualizer` to track chunk sizes
- [x] **Connection pooling** — Firebase Admin SDK manages Firestore connections

---

## 9. Deployment Suggestions

### Docker Compose (Production)
```yaml
# docker-compose.yml
version: "3.9"
services:
  backend:
    build: ./backend
    ports: ["8000:8000"]
    env_file: ./backend/.env
    volumes:
      - ./backend/firebase-key.json:/app/firebase-key.json:ro
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s

  frontend:
    build: ./frontend
    ports: ["3000:80"]
    depends_on: [backend]

  nginx:
    image: nginx:alpine
    ports: ["443:443", "80:80"]
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./certs:/etc/nginx/certs:ro
    depends_on: [backend, frontend]
```

### Platform Options
| Platform | Cost | Best For |
|---|---|---|
| **Railway** | $5/mo | Quick deploy, built-in SSL |
| **Fly.io** | Free tier | Global edge, low latency |
| **AWS ECS + CloudFront** | Variable | Production scale |
| **Vercel (frontend) + Railway (backend)** | Hybrid | Best DX |

---

## 10. Future Scalability Suggestions

1. **Authentication** — Add Firebase Auth or Auth0; issue JWTs; protect all endpoints
2. **Multi-tenancy** — Scope data by `organization_id` for multiple schools/tutors
3. **WebSocket for real-time** — Replace Firestore listeners with FastAPI WebSocket for lower latency
4. **Redis caching** — Cache assessment results, test data, and LLM responses
5. **Task queue** — Celery/ARQ for long-running AI calls and Word export generation
6. **CDN for static assets** — CloudFront/Cloudflare for test media (audio/video)
7. **Database migration** — Move from Firestore to PostgreSQL + SQLAlchemy for complex queries
8. **Monitoring** — Sentry for errors, Prometheus + Grafana for metrics
9. **CI/CD** — GitHub Actions: lint → test → build → deploy
10. **i18n** — react-intl for multilingual support (the app assesses language learners globally)
