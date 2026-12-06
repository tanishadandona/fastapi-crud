# Notes: FastAPI + JWT + React

My notes on how this project works. Read them in order.

| File | What it covers |
|---|---|
| [01-overview.md](01-overview.md) | The big picture: what talks to what |
| [02-database.md](02-database.md) | `app/db.py`: the User and Post tables, sessions, the startup migration |
| [03-auth-jwt.md](03-auth-jwt.md) | `app/user.py` + `app/schemas.py`: how login and JWT work |
| [04-routes.md](04-routes.md) | `app/app.py`: every endpoint and how it is protected |
| [05-request-flow.md](05-request-flow.md) | One request, step by step, from click to database |
| [06-frontend.md](06-frontend.md) | The React page and the Vite proxy |
| [07-run-and-test.md](07-run-and-test.md) | Commands to run, test with curl, and debug |
| [08-git-github.md](08-git-github.md) | Branch, commits, what is kept out of git, the push error |
