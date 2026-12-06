# 02. Database (`app/db.py`)

Database: SQLite file `test.db`, URL `sqlite+aiosqlite:///./test.db` (async driver).

## `User` table
```python
class User(SQLAlchemyBaseUserTableUUID, Base):
    posts = relationship("Post", back_populates="user")
```
- `SQLAlchemyBaseUserTableUUID` (from fastapi-users) adds the columns for me:
  `id`, `email`, `hashed_password`, `is_active`, `is_superuser`, `is_verified`.
- `posts` lets me write `user.posts` to get all posts of a user.
- The password is **never stored as plain text**, only `hashed_password`.

## `Post` table
| Column | Meaning |
|---|---|
| `id` | UUID, primary key |
| `user_id` | **owner** of the post, foreign key to `user.id` |
| `caption` | text |
| `url` | ImageKit URL of the file |
| `filetype` | `"image"` or `"video"` |
| `filename`, `file_id` | ImageKit name and id (`file_id` is needed to delete the file) |
| `created_at` | UTC time |

```python
user_id = Column(GUID, ForeignKey("user.id"), nullable=True)
user = relationship("User", back_populates="posts")
```
- `user` lets me write `post.user.email`.
- **`GUID` type**: the same type fastapi-users uses for `user.id`. If the two ids were stored differently (32 vs 36 characters), `post.user_id == user.id` would never be true.
- **`nullable=True`**: only because 3 old posts were made before login existed and have no owner.

## Relationships: the names must match
`back_populates` on each side must name the attribute on the **other** side:
```
User.posts  <──back_populates──>  Post.user
```
Bug I had: `User.post` (singular) but `Post.user` said `back_populates="posts"` → SQLAlchemy crashes on startup.

## `create_db_and_tables()` and the small migration
Runs once when the app starts (from `lifespan` in `app.py`).
1. `Base.metadata.create_all` creates **missing tables**.
2. But `create_all` **never adds a column** to a table that already exists. So:
```python
columns = await conn.execute(text("PRAGMA table_info(posts)"))
if "user_id" not in {row[1] for row in columns}:
    await conn.execute(text("ALTER TABLE posts ADD COLUMN user_id CHAR(36) REFERENCES user(id)"))
```
This adds `user_id` to an old `test.db` without deleting data.
In a bigger project, use **Alembic** for migrations instead.

## Sessions
```python
async def get_session():          # one DB session per request
    async with async_session() as session:
        yield session

async def get_user_db(session = Depends(get_session)):   # wraps the session for fastapi-users
    yield SQLAlchemyUserDatabase(session, User)
```
Routes ask for a session with `session: AsyncSession = Depends(get_session)`.

## Gotchas
- SQLite gives a column typed `UUID` *numeric* affinity: an id made only of digits gets stored as a float. Real UUIDs (with letters) are fine.
- In async SQLAlchemy you **cannot lazy-load** `post.user`: load it up front with `selectinload(Post.user)` (see 04-routes.md).
