# Wellio Frontend

AI-first personal health assistant — Vue 3 + TypeScript + Vite SPA.

## Tech stack

- **Vue 3** (`<script setup>`, Composition API) + **TypeScript** (strict)
- **Vite** build tooling
- **Vue Router** (lazy-loaded routes, auth guard)
- **Pinia** for UI/session state
- **TanStack Query** (`@tanstack/vue-query`) for all server state
- **TailwindCSS** + CSS variables (Medical Dark theme)
- **vee-validate** + **zod** for forms
- **Apache ECharts** (`vue-echarts`) for trend charts
- **lucide-vue-next** icons
- **vue-i18n** (English + Persian with automatic RTL)
- **axios** with single-flight token refresh
- **marked** + **DOMPurify** for sanitized markdown (chat / doctor report)

## Requirements

- Node 20+
- npm 10+

## Setup

```bash
cd frontend
npm install
cp .env.example .env   # adjust VITE_API_BASE_URL if needed
```

`VITE_API_BASE_URL` defaults to `http://localhost:8080`. All API calls go to
`${VITE_API_BASE_URL}/api/v1`; the system probes `/health` and `/ready` are at
the root.

## Scripts

| Script              | Description                                         |
| ------------------- | --------------------------------------------------- |
| `npm run dev`       | Start the Vite dev server (http://localhost:5173)   |
| `npm run build`     | Type-check (`vue-tsc`) then build for production     |
| `npm run typecheck` | Run `vue-tsc --noEmit` only                          |
| `npm run lint`      | ESLint over `.ts` / `.vue` (zero warnings allowed)   |
| `npm run preview`   | Preview the production build locally                 |
| `npm run format`    | Prettier write over `src`                            |

## Project structure

```
src/
├── api/          # axios client + per-domain API modules + queryClient
├── components/   # ui/ (primitives), common/, layout/, charts/, dashboard/, reminder/
├── composables/  # useToast, useApiError, useZodForm
├── features/     # feature-scoped query/mutation hooks (dashboard, reminders)
├── layouts/      # AuthLayout, MainLayout
├── locales/      # en, fa + i18n setup
├── router/       # routes + auth guard
├── stores/       # auth, ui, toast (Pinia)
├── styles/       # main.css (theme tokens)
├── types/        # api.ts (backend contract types)
├── utils/        # format, markdown, enums
└── views/        # one component per route
```

## Authentication

- Tokens are held in the Pinia `auth` store and persisted to `localStorage`.
  > The architecture spec prefers an HttpOnly refresh-token cookie. The backend
  > does not expose that flow yet, so this build uses `localStorage`; see the
  > note in `src/stores/auth.ts` to swap it later.
- An axios response interceptor performs a **single-flight** refresh on `401`
  (`POST /auth/refresh`), stores the rotated pair, and retries the request. On
  refresh failure the user is redirected to `/login`.

## Graceful degradation

Several documented domains (chat, uploads, labs, imaging, symptoms, dashboard,
doctor, appointments) may not be implemented on the backend yet. The app treats
`404 / 405 / 501` responses as "feature unavailable" and renders empty/info
states instead of crashing (see `src/composables/useApiError.ts` and the
`retry` policy in `src/api/queryClient.ts`).

## Docker

```bash
docker build -t wellio-frontend .
docker run -p 8080:80 wellio-frontend
```

The image is a multi-stage build (Node build → nginx static serve) with SPA
history fallback.
```
