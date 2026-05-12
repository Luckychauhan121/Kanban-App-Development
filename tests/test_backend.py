import os
import sys

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from fastapi.testclient import TestClient
from backend.app.main import app

# TestClient with lifespan=True triggers startup (init_db) automatically
client = TestClient(app, raise_server_exceptions=True)

def test_login_success():
    with client:
        response = client.post("/login", json={"username": "user", "password": "password"})
    assert response.status_code == 200
    data = response.json()
    assert "token" in data
    assert data["token"] == "dummy-token"

def test_login_wrong_password():
    with client:
        response = client.post("/login", json={"username": "user", "password": "wrong"})
    assert response.status_code == 401

def test_board_crud_flow():
    headers = {"Authorization": "Bearer dummy-token"}
    with client:
        # GET creates and returns the default board
        resp_get = client.get("/kanban/board", headers=headers)
        assert resp_get.status_code == 200
        board = resp_get.json()
        assert "columns" in board and "cards" in board
        assert isinstance(board["columns"], list)
        # cards is a dict (Record<id, Card>) matching the frontend data model

        # PUT updates the board
        new_board = {"columns": [{"id": "col-1", "name": "To Do"}], "cards": []}
        resp_put = client.put("/kanban/board", json=new_board, headers=headers)
        assert resp_put.status_code == 200
        assert resp_put.json() == new_board

        # GET again confirms persistence
        resp_get2 = client.get("/kanban/board", headers=headers)
        assert resp_get2.json() == new_board

def test_board_requires_auth():
    with client:
        resp = client.get("/kanban/board")
    assert resp.status_code == 401
