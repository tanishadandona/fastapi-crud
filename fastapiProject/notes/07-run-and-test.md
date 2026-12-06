# 07. Run and test

## Setup (first time)
`fastapiProject/.env` must contain:
```
IMAGE_PRIVATE_KEY=...
IMAGEKIT_PUBLIC_KEY=...
IMAGEKIT_URL_ENDPOINT=...
JWT_SECRET=<long random string>
```

## Run
```bash
# terminal 1: API on http://localhost:8000  (docs: http://localhost:8000/docs)
cd fastapiProject && .venv/bin/python main.py

# terminal 2: UI on http://localhost:5173
cd fastapiProject/frontend && npm run dev
```
"Address already in use" = a server is already running on that port. Find it: `lsof -iTCP:8000 -sTCP:LISTEN`.

## Test in /docs
Open http://localhost:8000/docs → **Authorize** → email as *username*, password → now every 🔒 route sends the token.

## Test with curl
```bash
B=localhost:8000

# register
curl -H 'Content-Type: application/json' -d '{"email":"a@example.com","password":"secret123"}' $B/auth/register

# log in and keep the token
TOKEN=$(curl -s -d 'username=a@example.com&password=secret123' $B/auth/jwt/login \
        | python3 -c 'import sys,json;print(json.load(sys.stdin)["access_token"])')

curl -H "Authorization: Bearer $TOKEN" $B/users/me     # 200
curl $B/feed                                          # 401: no token
curl -H "Authorization: Bearer junk" $B/feed          # 401: bad token
curl -H "Authorization: Bearer $TOKEN" $B/feed        # 200

# upload
curl -H "Authorization: Bearer $TOKEN" -F file=@photo.png -F caption=hi $B/upload

# delete (403 if it's not your post)
curl -X DELETE -H "Authorization: Bearer $TOKEN" $B/post/<post-id>
```

## Look inside the database
```bash
sqlite3 fastapiProject/test.db ".schema"
sqlite3 fastapiProject/test.db "select email, is_superuser from user"
sqlite3 fastapiProject/test.db "select caption, user_id from posts"

# make a user admin (can delete any post)
sqlite3 fastapiProject/test.db "update user set is_superuser=1 where email='a@example.com'"
```

## What I verified
| Case | Expected | Got |
|---|---|---|
| feed without token | 401 | 401 |
| bad token | 401 | 401 |
| wrong password | 400 | 400 |
| register, login, /users/me, feed | 200/201 | ok |
| delete another user's post | 403 | 403 |
| upload without token | 401 | 401 |
