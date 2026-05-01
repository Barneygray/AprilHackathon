def test_get_movies_public(client):
    res = client.get("/api/v1.0/movies")
    assert res.status_code == 200
    assert "data" in res.get_json()
 
 
def test_get_single_movie_requires_auth(client):
    res = client.get("/api/v1.0/movies/000000000000000000000000")
    assert res.status_code in (401, 400)
 
 
def test_user_cannot_create_movie(client, user_token):
    res = client.post(
        "/api/v1.0/movies",
        headers={
            "Authorization": f"Bearer {user_token}"
        },
        data={
            "title": "Forbidden Movie",
            "genres": "Drama",
            "year": "2024",
            "director": "Tester",
            "plot": "Plot",
            "posterUrl": "url",
            "runtime": "120",
            "actors": "Actor"
        }
    )
 
    assert res.status_code == 403
 
 
def test_admin_can_create_movie(client, admin_token):
    res = client.post(
        "/api/v1.0/movies",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        data={
            "title": "Admin Movie",
            "genres": "Drama",
            "year": "2024",
            "director": "Admin",
            "plot": "Plot",
            "posterUrl": "url",
            "runtime": "120",
            "actors": "Actor"
        }
    )
 
    assert res.status_code == 201
    assert "id" in res.get_json()

def test_create_movie_without_token(client):
    res = client.post(
        "/api/v1.0/movies",
        data={
            "title": "No Token Movie",
            "genres": "Drama",
            "year": "2024",
            "director": "Tester",
            "plot": "Plot",
            "posterUrl": "url",
            "runtime": "120",
            "actors": "Actor"
        }
    )

    assert res.status_code == 401

def test_admin_can_update_movie(client, admin_token):
    create = client.post(
        "/api/v1.0/movies",
        headers={"Authorization": f"Bearer {admin_token}"},
        data={
            "title": "Original",
            "genres": "Drama",
            "year": "2024",
            "director": "Admin",
            "plot": "Plot",
            "posterUrl": "url",
            "runtime": "120",
            "actors": "Actor"
        }
    )

    movie_id = create.get_json()["id"]

    update = client.put(
        f"/api/v1.0/movies/{movie_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
        data={"title": "Updated"}
    )

    assert update.status_code == 200

def test_user_cannot_delete_movie(client, user_token):
    res = client.delete(
        "/api/v1.0/movies/000000000000000000000000",
        headers={"Authorization": f"Bearer {user_token}"}
    )

    assert res.status_code == 403

def test_admin_delete_nonexistent_movie(client, admin_token):
    res = client.delete(
        "/api/v1.0/movies/000000000000000000000000",
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert res.status_code == 404

def test_invalid_movie_id_format(client, admin_token):
    res = client.get(
        "/api/v1.0/movies/not-a-valid-id",
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert res.status_code == 400