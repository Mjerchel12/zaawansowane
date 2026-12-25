# ===================== MOVIES =====================
def test_create_movie(client, auth_headers):
    r = client.post(
        "/movies",
        json={"movie_id": 100, "title": "New", "genres": ["Drama"]},
        headers=auth_headers,
    )
    assert r.status_code == 201
    body = r.json()
    assert body["movieId"] == 100
    assert body["title"] == "New"
    assert body["genres"] == ["Drama"]
    assert client.get("/movies/100").status_code == 200


def test_read_movie(client, sample_movie):
    r = client.get("/movies/1")
    assert r.status_code == 200
    assert r.json()["title"] == "Test Movie"


def test_read_movie_not_found(client):
    assert client.get("/movies/999").status_code == 404


def test_update_movie(client, auth_headers, sample_movie):
    r = client.put("/movies/1", json={"title": "Updated"}, headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["title"] == "Updated"
    assert client.get("/movies/1").json()["title"] == "Updated"


def test_delete_movie(client, auth_headers, sample_movie):
    assert client.delete("/movies/1", headers=auth_headers).status_code == 204
    assert client.get("/movies/1").status_code == 404


def test_list_movies(client, sample_movie):
    r = client.get("/movies")
    assert r.status_code == 200
    assert len(r.json()) == 1


# ===================== LINKS =====================
def test_create_link(client, auth_headers, sample_movie):
    r = client.post(
        "/links",
        json={"movie_id": 1, "imdb_id": 111, "tmdb_id": 222},
        headers=auth_headers,
    )
    assert r.status_code == 201
    assert r.json()["imdbId"] == 111


def test_read_link(client, sample_link):
    assert client.get("/links/1").json()["imdbId"] == 123456


def test_read_link_not_found(client):
    assert client.get("/links/999").status_code == 404


def test_update_link(client, auth_headers, sample_link):
    r = client.put("/links/1", json={"imdb_id": 999999}, headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["imdbId"] == 999999


def test_delete_link(client, auth_headers, sample_link):
    assert client.delete("/links/1", headers=auth_headers).status_code == 204
    assert client.get("/links/1").status_code == 404


# ===================== RATINGS =====================
def test_create_rating(client, auth_headers, sample_movie):
    r = client.post(
        "/ratings",
        json={"user_id": 20, "movie_id": 1, "rating": 3.0, "timestamp": 1700000001},
        headers=auth_headers,
    )
    assert r.status_code == 201
    assert r.json()["rating"] == 3.0


def test_read_rating(client, sample_rating):
    assert client.get("/ratings/10/1/1700000000").json()["rating"] == 4.5


def test_read_rating_not_found(client):
    assert client.get("/ratings/999/999/999").status_code == 404


def test_update_rating(client, auth_headers, sample_rating):
    r = client.put(
        "/ratings/10/1/1700000000",
        json={"rating": 5.0},
        headers=auth_headers,
    )
    assert r.status_code == 200
    assert r.json()["rating"] == 5.0


def test_delete_rating(client, auth_headers, sample_rating):
    assert client.delete("/ratings/10/1/1700000000", headers=auth_headers).status_code == 204
    assert client.get("/ratings/10/1/1700000000").status_code == 404


# ===================== TAGS =====================
def test_create_tag(client, auth_headers, sample_movie):
    r = client.post(
        "/tags",
        json={"user_id": 20, "movie_id": 1, "tag": "scary", "timestamp": 1700000002},
        headers=auth_headers,
    )
    assert r.status_code == 201
    assert r.json()["tag"] == "scary"


def test_read_tag(client, sample_tag):
    assert client.get("/tags/10/1/funny/1700000000").json()["tag"] == "funny"


def test_read_tag_not_found(client):
    assert client.get("/tags/999/999/nope/999").status_code == 404


def test_update_tag(client, auth_headers, sample_tag):
    r = client.put(
        "/tags/10/1/funny/1700000000",
        json={"tag": "hilarious", "timestamp": 1700000003},
        headers=auth_headers,
    )
    assert r.status_code == 200
    assert r.json()["tag"] == "hilarious"
    assert client.get("/tags/10/1/hilarious/1700000003").status_code == 200


def test_delete_tag(client, auth_headers, sample_tag):
    assert client.delete("/tags/10/1/funny/1700000000", headers=auth_headers).status_code == 204
    assert client.get("/tags/10/1/funny/1700000000").status_code == 404