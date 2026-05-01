import sys
import os
import pytest
 
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
 
from app import app
 
 
@pytest.fixture
def client():
    app.testing = True
    with app.test_client() as client:
        yield client
 
 
@pytest.fixture
def admin_token(client):
    client.post(
        "/auth/register",
        data={
            "username": "admin_test",
            "password": "password",
            "admin": "true"
        }
    )
 
    res = client.post(
        "/auth/login",
        data={
            "username": "admin_test",
            "password": "password"
        }
    )
 
    return res.get_json()["token"]
 
 
@pytest.fixture
def user_token(client):
    client.post(
        "/auth/register",
        data={
            "username": "user_test",
            "password": "password",
            "admin": "false"
        }
    )
 
    res = client.post(
        "/auth/login",
        data={
            "username": "user_test",
            "password": "password"
        }
    )
 
    return res.get_json()["token"]