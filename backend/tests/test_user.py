from importlib import import_module
from unittest.mock import MagicMock

from fastapi import FastAPI
from fastapi.testclient import TestClient

from user_backend.routers import router

handlers = import_module("user_backend.routers.user")

app = FastAPI()
app.include_router(router)
client = TestClient(app)


def test_create_user_returns_created_and_id(monkeypatch):
    database = MagicMock()

    def assign_id(user):
        user.id = 42

    database.add.side_effect = assign_id
    connection = MagicMock()
    connection.__enter__.return_value = database
    monkeypatch.setattr(handlers, "Database", lambda: connection)

    response = client.post(
        "/api/v1/users/", json={"name": "Anna", "age": 20, "male": False}
    )

    assert response.status_code == 201
    assert response.json() == 42
    database.commit.assert_called_once()


def test_read_and_update_created_user(monkeypatch, tmp_path):
    from user_backend.models.base import Base

    database = handlers.Database(f"sqlite:///{(tmp_path / 'test.db').as_posix()}")
    with database as session:
        Base.metadata.create_all(session.get_bind())
    monkeypatch.setattr(handlers, "Database", lambda: database)

    url = "/api/v1/users/"
    data = {"name": "Anna", "age": 20, "male": False}
    created = client.post(url, json=data)
    assert created.status_code == 201
    user_id = created.json()
    expected = {"id": user_id, **data}
    assert client.get(url).json() == [expected]
    item = f"{url}{user_id}"
    assert client.get(item).json() == expected
    assert client.put(item, json={"age": 21}).status_code == 204
    assert client.get(item).json() == {**expected, "age": 21}
