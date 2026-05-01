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