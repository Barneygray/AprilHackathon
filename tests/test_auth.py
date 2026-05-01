def test_register_user(client):
    res = client.post(
        "/auth/register",
        data={
            "username": "newuser",
            "password": "password",
            "admin": "false"
        }
    )
    assert res.status_code in (201, 409)
 
 
def test_login_user(client):
    client.post(
        "/auth/register",
        data={
            "username": "loginuser",
            "password": "password",
            "admin": "false"
        }
    )
 
    res = client.post(
        "/auth/login",
        data={
            "username": "loginuser",
            "password": "password"
        }
    )
 
    body = res.get_json()
    assert res.status_code == 200
    assert "token" in body
    assert body["is_admin"] is False
 
 
def test_login_invalid_password(client):
    client.post(
        "/auth/register",
        data={
            "username": "badpass",
            "password": "password",
            "admin": "false"
        }
    )
 
    res = client.post(
        "/auth/login",
        data={
            "username": "badpass",
            "password": "wrongpass"
        }
    )
 
    assert res.status_code == 401

def test_login_nonexistent_user(client):
    res = client.post(
        "/auth/login",
        data={
            "username": "ghost",
            "password": "password"
        }
    )
    assert res.status_code == 401

def test_register_missing_fields(client):
    res = client.post(
        "/auth/register",
        data={
            "username": "incomplete"
        }
    )
    assert res.status_code == 400

def test_register_invalid_admin_value(client):
    res = client.post(
        "/auth/register",
        data={
            "username": "badadmin",
            "password": "password",
            "admin": "yes"
        }
    )
    assert res.status_code == 400