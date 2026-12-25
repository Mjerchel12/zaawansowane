def test_create_movie(client):
    resp = client.post("/movies", json={"movie_id": 100, "title": "New", "genres": ["Drama"]})
    assert resp.status_code == 201
    data = resp.json()
    assert data["movieId"] == 100
    assert data["title"] == "New"
    assert data["genres"] == ["Drama"]
    # weryfikacja, że element jest w bazie
    assert client.get("/movies/100").status_code == 200


def test_read_movie(client, sample_movie):
    resp = client.get("/movies/1")
    assert resp.status_code == 200
    assert resp.json()["title"] == "Test Movie"


def test_read_movie_not_found(client):
    resp = client.get("/movies/999")
    assert resp.status_code == 404


def test_update_movie(client, sample_movie):
    resp = client.put("/movies/1", json={"title": "Updated"})
    assert resp.status_code == 200
    assert resp.json()["title"] == "Updated"
    # zmiana widoczna w bazie
    assert client.get("/movies/1").json()["title"] == "Updated"


def test_delete_movie(client, sample_movie):
    resp = client.delete("/movies/1")
    assert resp.status_code == 204
    assert client.get("/movies/1").status_code == 404


def test_list_movies_count(client, sample_movie):
    resp = client.get("/movies")
    assert resp.status_code == 200
    assert len(resp.json()) == 1


def test_create_link(client, sample_movie):
    resp = client.post("/links", json={"movie_id": 1, "imdb_id": 111, "tmdb_id": 222})
    assert resp.status_code == 201
    assert resp.json()["imdbId"] == 111


def test_read_link(client, sample_link):
    resp = client.get("/links/1")
    assert resp.status_code == 200
    assert resp.json()["imdbId"] == 123456


def test_read_link_not_found(client):
    assert client.get("/links/999").status_code == 404


def test_update_link(client, sample_link):
    resp = client.put("/links/1", json={"imdb_id": 999999})
    assert resp.status_code == 200
    assert resp.json()["imdbId"] == 999999


def test_delete_link(client, sample_link):
    assert client.delete("/links/1").status_code == 204
    assert client.get("/links/1").status_code == 404


def test_create_rating(client, sample_movie):
    resp = client.post(
        "/ratings",
        json={"user_id": 20, "movie_id": 1, "rating": 3.0, "timestamp": 1700000001},
    )
    assert resp.status_code == 201
    assert resp.json()["rating"] == 3.0


def test_read_rating(client, sample_rating):
    resp = client.get("/ratings/10/1/1700000000")
    assert resp.status_code == 200
    assert resp.json()["rating"] == 4.5


def test_read_rating_not_found(client):
    assert client.get("/ratings/999/999/999").status_code == 404


def test_update_rating(client, sample_rating):
    resp = client.put("/ratings/10/1/1700000000", json={"rating": 5.0})
    assert resp.status_code == 200
    assert resp.json()["rating"] == 5.0


def test_delete_rating(client, sample_rating):
    assert client.delete("/ratings/10/1/1700000000").status_code == 204
    assert client.get("/ratings/10/1/1700000000").status_code == 404

def test_create_tag(client, sample_movie):
    resp = client.post(
        "/tags",
        json={"user_id": 20, "movie_id": 1, "tag": "scary", "timestamp": 1700000002},
    )
    assert resp.status_code == 201
    assert resp.json()["tag"] == "scary"


def test_read_tag(client, sample_tag):
    resp = client.get("/tags/10/1/funny/1700000000")
    assert resp.status_code == 200
    assert resp.json()["tag"] == "funny"


def test_read_tag_not_found(client):
    assert client.get("/tags/999/999/nope/999").status_code == 404


def test_update_tag(client, sample_tag):
    resp = client.put(
        "/tags/10/1/funny/1700000000",
        json={"tag": "hilarious", "timestamp": 1700000003},
    )
    assert resp.status_code == 200
    assert resp.json()["tag"] == "hilarious"
    assert client.get("/tags/10/1/hilarious/1700000003").status_code == 200


def test_delete_tag(client, sample_tag):
    assert client.delete("/tags/10/1/funny/1700000000").status_code == 204
    assert client.get("/tags/10/1/funny/1700000000").status_code == 404