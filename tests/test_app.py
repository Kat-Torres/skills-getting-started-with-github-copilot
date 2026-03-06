import pytest
from fastapi.testclient import TestClient
from src.app import app

client = TestClient(app, follow_redirects=True)


def test_root_redirect():
    response = client.get("/")
    assert response.status_code == 200
    assert "Mergington High School" in response.text


def test_get_activities():
    response = client.get("/activities")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert "Chess Club" in data
    assert "Programming Class" in data
    # Check structure
    chess = data["Chess Club"]
    assert "description" in chess
    assert "schedule" in chess
    assert "max_participants" in chess
    assert "participants" in chess
    assert isinstance(chess["participants"], list)


def test_signup_success():
    # Use an activity with space in name, encode properly
    response = client.post("/activities/Chess%20Club/signup?email=test@example.com")
    assert response.status_code == 200
    data = response.json()
    assert "Signed up test@example.com for Chess Club" in data["message"]

    # Verify added
    response = client.get("/activities")
    data = response.json()
    assert "test@example.com" in data["Chess Club"]["participants"]


def test_signup_duplicate():
    # First signup
    client.post("/activities/Programming%20Class/signup?email=duplicate@example.com")
    # Second attempt
    response = client.post("/activities/Programming%20Class/signup?email=duplicate@example.com")
    assert response.status_code == 400
    data = response.json()
    assert "already signed up" in data["detail"]


def test_signup_nonexistent_activity():
    response = client.post("/activities/Nonexistent/signup?email=test@example.com")
    assert response.status_code == 404
    data = response.json()
    assert "Activity not found" in data["detail"]


def test_unregister_success():
    # First signup
    client.post("/activities/Gym%20Class/signup?email=remove@example.com")
    # Then remove
    response = client.delete("/activities/Gym%20Class/participants?email=remove@example.com")
    assert response.status_code == 200
    data = response.json()
    assert "Unregistered remove@example.com from Gym Class" in data["message"]

    # Verify removed
    response = client.get("/activities")
    data = response.json()
    assert "remove@example.com" not in data["Gym Class"]["participants"]


def test_unregister_nonexistent_activity():
    response = client.delete("/activities/Nonexistent/participants?email=test@example.com")
    assert response.status_code == 404
    assert "Activity not found" in response.json()["detail"]


def test_unregister_nonexistent_participant():
    response = client.delete("/activities/Chess%20Club/participants?email=nonexistent@example.com")
    assert response.status_code == 404
    assert "Participant not found" in response.json()["detail"]