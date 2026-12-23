from fastapi.testclient import TestClient
from app import app

client = TestClient(app)


#builds a good request, and lets each test change only the part it cares about
def send(**changes):
    request = {"player": "LeBron James", "opponent": "BOS", "home": True, "stat": "PTS", "line": 20.5}
    request.update(changes)
    return client.post("/predict", json=request)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_good_prediction():
    response = send()
    assert response.status_code == 200
    assert response.json()["pick"] in ["OVER", "UNDER"]
    assert 0.5 <= response.json()["confidence"] <= 1


def test_line_changes_the_pick():
    assert send(line=0.5).json()["pick"] == "OVER"
    assert send(line=60.5).json()["pick"] == "UNDER"


def test_name_without_accents():
    response = send(player="luka doncic")
    assert response.status_code == 200
    assert response.json()["player"] == "Luka Dončić"


def test_unknown_player():
    assert send(player="Fake Player").status_code == 404


def test_unknown_opponent():
    assert send(opponent="XYZ").status_code == 404


def test_bad_stat():
    assert send(stat="DUNKS").status_code == 422


def test_negative_line():
    assert send(line=-3).status_code == 422