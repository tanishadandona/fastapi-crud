# 01. Overview

## What the app does
A small photo/video posting app:
- Users **register** and **log in**.
- Logged-in users **upload** an image or video (stored on ImageKit), see the **feed**, and **delete their own posts**.

## The pieces

```
React page (localhost:5173)
   │  fetch("/api/...")  + header  Authorization: Bearer <JWT>
   ▼
Vite proxy  ── strips "/api" ──►  FastAPI (localhost:8000)
                                     │
            ┌────────────────────────┼─────────────────────────┐
            ▼                        ▼                         ▼
       app/user.py              app/db.py                 app/image.py
   login, JWT, who is       SQLite tables (user,       ImageKit client
   the current user         posts) and sessions        (file storage)
```

## Files in `app/`
| File | Job |
|---|---|
| `app.py` | Creates the FastAPI app, adds auth routes, defines `/upload`, `/feed`, `/post/{id}` |
| `db.py` | Database connection, `User` and `Post` tables, `get_session()` |
| `user.py` | fastapi-users setup: password hashing, JWT, `current_active_user` |
| `schemas.py` | Pydantic shapes: `UserRead`, `UserCreate`, `UserUpdate` |
| `image.py` | ImageKit client, keys read from `.env` |

## Two words to keep apart
- **Authentication** = *who are you?* Proven by a valid token. Fails with **401 Unauthorized**.
- **Authorization** = *are you allowed to do this?* Checked in my own code (e.g. "is this your post?"). Fails with **403 Forbidden**.

## Libraries
- **FastAPI**: the web framework.
- **SQLAlchemy (async) + aiosqlite**: database access, SQLite file `test.db`.
- **fastapi-users**: ready-made register/login/JWT/user routes.
- **imagekitio**: uploads files to ImageKit.
- **python-dotenv**: loads secrets from `.env`.
