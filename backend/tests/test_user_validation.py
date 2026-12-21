from fastapi import FastAPI
from fastapi.testclient import TestClient

from user_backend.routers import router

app = FastAPI()
app.include_router(router)


def test_create_user_rejects_non_numeric_age():
    with TestClient(app) as client:
        response = client.post("/api/v1/users/", json={"name": "Anna", "age": "invalid"})

    assert response.status_code == 422
