# 04. Routes (`app/app.py`)

## Auth routes (made by fastapi-users)
```python
app.include_router(fastapi_users.get_register_router(UserRead, UserCreate), prefix="/auth", tags=["auth"])
app.include_router(fastapi_users.get_auth_router(auth_backend),            prefix="/auth/jwt", tags=["auth"])
app.include_router(fastapi_users.get_users_router(UserRead, UserUpdate),   prefix="/users", tags=["users"])
```

| Method + path | Body | Token? | Returns |
|---|---|---|---|
| `POST /auth/register` | JSON `{"email","password"}` | no | the new user (201) |
| `POST /auth/jwt/login` | **form**: `username`=email, `password` | no | `{"access_token","token_type":"bearer"}` |
| `POST /auth/jwt/logout` | none | yes | 204 |
| `GET /users/me` | none | yes | me |
| `PATCH /users/me` | JSON, fields to change | yes | me |

Login is a **form**, not JSON, and the field is called `username` even though it holds the email. That is the OAuth2 standard.

Error codes from fastapi-users:
- `400 LOGIN_BAD_CREDENTIALS`: wrong email or password.
- `400 REGISTER_USER_ALREADY_EXISTS`: email taken.

## My routes

### `POST /upload`
- Needs a token: `user: User = Depends(current_active_user)`.
- Form fields: `file`, `caption`.
- Saves the file to a temp file → uploads to ImageKit → saves a `Post` with **`user_id=user.id`** → deletes the temp file (in `finally`).
- `filetype` = `"video"` if the content type starts with `video/`, else `"image"`.

### `GET /feed`
- Needs a token.
- Newest first: `order_by(Post.created_at.desc())`.
- `selectinload(Post.user)` loads all owners in one extra query. Without it, reading `post.user` in async code raises an error.
- Each post also returns:
  - `owner_email`: who posted it (`None` for old posts).
  - `is_owner`: `post.user_id == user.id`, used by the UI to show the Delete button.

### `DELETE /post/{post_id}`
- Needs a token.
- `400` if the id is not a valid UUID, `404` if the post doesn't exist.
- **Authorization check** (my own code):
  ```python
  if post.user_id is not None and post.user_id != user.id and not user.is_superuser:
      raise HTTPException(status_code=403, detail="You can only delete your own posts")
  ```
  Owner or superuser can delete. Old posts with no owner: any logged-in user can delete.
- Deletes the file on ImageKit (looks up `file_id` by name for old posts), then the DB row.

## Status codes in this project
| Code | Meaning here |
|---|---|
| 200 / 201 / 204 | OK / created / OK with no body |
| 400 | bad input (bad id, wrong password, email taken) |
| 401 | no token, bad token or expired token |
| 403 | logged in but not allowed (not your post) |
| 404 | post not found |
| 500 / 502 | server error / ImageKit failed |

## Pattern: why `except HTTPException: raise`
```python
try:
    ...
    raise HTTPException(404, ...)
except HTTPException:
    raise              # keep my 404/403 as they are
except Exception as e:
    raise HTTPException(500, ...)   # anything unexpected becomes 500
```
Without the first `except`, my 403/404 would be caught by `except Exception` and turned into a 500.
