# NutriGuide Pro

Multi-role personalized diet platform for resume-ready demo launch.

## Features
- User, Doctor, Admin authentication and role-based access
- Personalized diet generation with ML + rule engine
- User preferences: veg/non-veg, preferred foods, disliked foods, health conditions
- Diet change request workflow (user request -> doctor/admin review)
- Progress tracking and diet history
- Automatic daily diet refresh (scheduler)

## Local Run
1. Install:
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
2. Configure:
```bash
copy .env.example .env
```
3. Start API:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8010 --reload
```
4. Open `frontend/index.html`.

## Resume Launch (Render + Vercel)

### 1. Deploy backend on Render
- Push repo to GitHub.
- In Render: `New +` -> `Blueprint` and select this repo.
- Render uses `render.yaml` to create:
  - `nutriguide-api` web service
  - `nutriguide-db` Postgres
- Set these required env vars in Render:
  - `JWT_SECRET_KEY`
  - `ADMIN_SIGNUP_KEY`
  - `CORS_ALLOW_ORIGINS` (set to your Vercel domain)

### 2. Deploy frontend on Vercel
- Import repo in Vercel.
- Set **Root Directory** to `frontend`.
- After deploy, edit `frontend/config.js` and set:
```js
window.DIET_API_BASE_URL = "https://your-render-backend.onrender.com";
```
- Redeploy frontend.

### 3. Seed demo accounts
Run once (local or Render shell):
```bash
python scripts/seed_demo_accounts.py
```
Default demo credentials:
- user: `demo.user@nutriguide.app` / `DemoUser@123`
- doctor: `demo.doctor@nutriguide.app` / `DemoDoctor@123`
- admin: `demo.admin@nutriguide.app` / `DemoAdmin@123`

## Demo Safety Note
Use this disclaimer on your live page:
`This project is for educational/demo purposes and not medical advice.`

## API Highlights
- `POST /auth/register`
- `POST /auth/login`
- `POST /predict`
- `GET /user/{id}/progress`
- `GET /user/{id}/diet-history`
- `PUT /user/{id}/preferences`
- `POST /user/{id}/change-diet`
- `GET /doctor/change-requests`
- `POST /doctor/change-requests/{id}/review`
- `GET /admin/overview`

## Notes
- Existing old SQLite database schema may conflict with new tables. Start with a fresh DB file for local testing.
- Replace weak/default secrets before public launch.
