# 08. Git and GitHub

## Branch and commits
Branch: `feature/jwt-auth-react-ui` (made from `main`).

1. Move products API into `products-api/` and set up uv project
2. Add FastAPI image upload app with ImageKit storage
3. Add JWT login with fastapi-users and protect post routes
4. Add React feed UI with login and dev panel

## Kept out of git (the repo is public)
| File | Why | How |
|---|---|---|
| `.env` | ImageKit keys + `JWT_SECRET` | `.gitignore` |
| `test.db` | user emails + password hashes | `*.db` in `.gitignore` |
| `frontend/node_modules/` | huge, rebuilt by `npm install` | `frontend/.gitignore` |

Rule: **anything pushed to a public repo is public forever**, even if deleted later (it stays in history and may already be copied). Check before pushing:
```bash
git status
git diff --cached --stat
```

## The push error (403 / "create a fork?")
Two GitHub accounts are logged in on this Mac:
- `tanishadandona`: **owns** `fastapi-crud`.
- `tanishadandona7`: the **active** one, has no access to that repo.

So the push is refused. Don't click **Create Fork** (it copies the repo to the other account).

Fix, option 1: push as the owner
```bash
gh auth status                       # see which account is active
gh auth switch -u tanishadandona
git push -u origin feature/jwt-auth-react-ui
```
Fix, option 2: on github.com as `tanishadandona` → repo → Settings → Collaborators → add `tanishadandona7`, accept the invite, push again.

## After pushing
Open a pull request `feature/jwt-auth-react-ui` → `main`:
```bash
gh pr create --base main --head feature/jwt-auth-react-ui
```
