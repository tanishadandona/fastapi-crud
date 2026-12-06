# 05. One request, step by step

## Logging in
1. User types email + password in React and clicks **Log in**.
2. React: `POST /api/auth/jwt/login` with form `username=<email>&password=<password>`.
3. Vite proxy → `POST http://localhost:8000/auth/jwt/login`.
4. fastapi-users finds the user by email, checks the password against `hashed_password`.
5. Correct → it builds a JWT `{sub: user.id, aud, exp: now+1h}`, signs it with `SECRET`, returns `{"access_token": "..."}`.
6. React saves the token in `localStorage` and calls `GET /users/me` to show who is logged in.

## Uploading a post
1. Click **Post** → React: `POST /api/upload` with `FormData(file, caption)` and header `Authorization: Bearer eyJ...`.
2. Vite proxy → `POST http://localhost:8000/upload`.
3. FastAPI resolves the dependencies **before** my function:
   - `get_session()` → opens a DB session.
   - `current_active_user` → reads the header, checks signature + expiry, loads the user.
     Anything wrong → **401**, stop.
4. `upload_file(...)` runs with `user` filled in:
   temp file → ImageKit → `Post(user_id=user.id, ...)` → `commit()`.
5. Returns the post. React reloads `/feed`; the new post has `is_owner: true`, so it shows a Delete button.

## Deleting someone else's post
1. `DELETE /api/post/<id>` with a valid token.
2. Token OK (authentication passes).
3. My check: `post.user_id != user.id` and not superuser → **403**. Nothing is deleted.

## When the token expires
After 1 hour any protected call returns **401**. The React `api()` helper sees the 401, deletes the token and shows the login screen ("Your session expired").
