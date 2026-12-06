# 03. Authentication and JWT (`app/user.py`, `app/schemas.py`)

## What a JWT is
A **JSON Web Token** is a string in 3 parts separated by dots:
```
header.payload.signature
eyJhbGciOi...  .  eyJzdWIiOi...  .  HsxfUKo8T...
```
- **payload** (readable by anyone, just base64):
  ```json
  { "sub": "<user id>", "aud": ["fastapi-users:auth"], "exp": 1796569068 }
  ```
  `sub` = which user, `exp` = expiry time (Unix seconds).
- **signature** = made with my `SECRET`. If anyone changes the payload, the signature no longer matches and the server rejects it.
- So: **anyone can read a JWT, nobody can forge one without the secret.** Never put passwords or private data in it.

## The secret
```python
SECRET = os.getenv("JWT_SECRET")
if not SECRET:
    raise RuntimeError("JWT_SECRET is not set: add it to fastapiProject/.env")
```
- Lives in `.env` (which is in `.gitignore`), not in the code.
- Before it was `"qwertyuiop"` in the code: anyone reading the repo could make tokens for any user.
- New random secret: `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
- Changing the secret logs everyone out (old tokens stop working).

## The parts of `user.py`, top to bottom
| Piece | Job |
|---|---|
| `UserManager` | User logic: hashes passwords on register, checks them on login. Hooks like `on_after_register` can send emails later. |
| `get_user_manager` | Gives FastAPI a `UserManager` per request (uses `get_user_db`). |
| `BearerTransport(tokenUrl="auth/jwt/login")` | Token travels in the header `Authorization: Bearer <token>`. `tokenUrl` makes the **Authorize** button in `/docs` work. |
| `JWTStrategy(secret=SECRET, lifetime_seconds=3600)` | Tokens are JWTs signed with `SECRET`, valid **1 hour**. |
| `auth_backend` | Transport + strategy together, named `"jwt"`. |
| `fastapi_users` | Main object: builds the routers. |
| **`current_active_user`** | The dependency that protects a route. |

## How to protect any route
```python
from app.user import current_active_user
from app.db import User

@app.get("/something")
async def something(user: User = Depends(current_active_user)):
    return {"hello": user.email}
```
Before my function runs, `current_active_user`:
1. reads the `Authorization` header,
2. checks the signature with `SECRET`,
3. checks `exp`,
4. loads the user from `sub` and checks `is_active`.

If any step fails → **401**, and my function never runs.

Other variants:
- `fastapi_users.current_user(active=True, superuser=True)`: admins only.
- `fastapi_users.current_user(optional=True)`: user or `None`, never 401.

## Schemas (`app/schemas.py`)
| Schema | Used for |
|---|---|
| `UserRead` | What the API **returns** about a user (no password!) |
| `UserCreate` | Body of `POST /auth/register`: `email`, `password` |
| `UserUpdate` | Body of `PATCH /users/me` |

## Logout with JWT
A JWT can't really be "deleted" on the server: it is valid until `exp`. Logging out means the **client throws the token away**. That is why the lifetime is short (1 hour).

## Where the browser keeps the token
The React page stores it in `localStorage`. OK for learning; in production prefer a short-lived token in an **httpOnly cookie** (`CookieTransport`), because JavaScript (and any XSS) can read `localStorage`.
