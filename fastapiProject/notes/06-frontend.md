# 06. Frontend (`frontend/`)

React + Vite. Everything is in `src/App.jsx`, styles in `src/App.css`.

## The proxy (`vite.config.js`)
```js
proxy: { '/api': { target: 'http://localhost:8000', rewrite: (p) => p.replace(/^\/api/, '') } }
```
The page calls `/api/feed`; Vite forwards it to `http://localhost:8000/feed`.
To the browser it's the same origin (5173), so **no CORS setup is needed in FastAPI**.
(If the frontend is ever served from another domain, add `CORSMiddleware` in `app.py`.)

## The `api()` helper
Every request goes through one function:
- adds `Authorization: Bearer <token>` when logged in,
- sends JSON (`body`) or a form (`form`),
- writes each call to the **request log** (Dev panel),
- on **401**: logs out automatically,
- on error: throws with the server's `detail` message.

## Components
| Component | Shows |
|---|---|
| `AuthScreen` | Log in / Sign up card |
| `Composer` | Caption + "Add photo/video" + preview + Post |
| `Media` | Image or video; "Image unavailable" if the URL is broken |
| `DevPanel` | Side drawer: the token, its decoded payload, expiry countdown, request log |
| `App` | Top bar, feed, toasts, holds the token and user |

## Decoding the token in the browser
`decodeJwt()` just base64-decodes the middle part to **display** it. The browser does not verify anything; only the server (with `SECRET`) can.

## Commands
```bash
cd fastapiProject/frontend
npm install      # first time only
npm run dev      # http://localhost:5173
npm run build    # production files in dist/
```
