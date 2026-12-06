# FastAPI CRUD

A simple FastAPI backend that does CRUD (Create, Read, Update, Delete) operations on products. The data is kept in memory.

## Run

```bash
pipenv install
pipenv run uvicorn main:app --reload
```

Interactive docs: http://127.0.0.1:8000/docs

## Product endpoints

| Operation | Method | Endpoint | Input |
|-----------|--------|----------|-------|
| Create | POST | `/product` | JSON body: `{"name": "Pen", "price": 20, "stock": 2}` |
| Read | GET | `/product?id=1001` | `id` is optional and defaults to the newest product |
| Read one field | GET | `/product/{field}?id=1001` | |
| Replace | PUT | `/product?id=1001&name=Pen&price=25&stock=10` | |
| Partial update | PATCH | `/product?id=1001` | JSON body: `{"stock": 5}` |
| Delete | DELETE | `/product?id=1001` | |

There are also shipment endpoints: `/shipment/latest` and `/shipment/{id}`.
