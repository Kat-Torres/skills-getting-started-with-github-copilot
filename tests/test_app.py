import pytest
from fastapi.testclient import TestClient
from src.app import app


@pytest.fixture
def client():
    """Fixture to provide a TestClient for the FastAPI app."""
    return TestClient(app)


def test_root_redirect(client):
    """Test that GET / redirects to /static/index.html."""
    response = client.get("/")
    assert response.status_code == 307  # Temporary redirect
    assert response.headers["location"] == "/static/index.html"


def test_get_activities(client):
    """Test GET /activities returns all activities with correct structure."""
    response = client.get("/activities")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert len(data) == 9  # Based on the in-memory data

    # Check a sample activity structure
    chess_club = data["Chess Club"]
    assert "description" in chess_club
    assert "schedule" in chess_club
    assert "max_participants" in chess_club
    assert "participants" in chess_club
    assert isinstance(chess_club["participants"], list)


def test_signup_success(client):
    """Test successful signup for an activity."""
    email = "newstudent@mergington.edu"
    activity = "Programming Class"
    response = client.post(f"/activities/{activity}/signup?email={email}")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert email in data["message"]

    # Verify the participant was added
    response2 = client.get("/activities")
    data2 = response2.json()
    assert email in data2[activity]["participants"]


def test_signup_duplicate_email(client):
    """Test that signing up with the same email twice fails."""
    email = "duplicate@mergington.edu"
    activity = "Gym Class"

    # First signup
    client.post(f"/activities/{activity}/signup?email={email}")

    # Second signup should fail
    response = client.post(f"/activities/{activity}/signup?email={email}")
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "already signed up" in data["detail"]


def test_signup_invalid_activity(client):
    """Test signup for a non-existent activity returns 404."""
    email = "test@mergington.edu"
    invalid_activity = "NonExistentActivity"
    response = client.post(f"/activities/{invalid_activity}/signup?email={email}")
    assert response.status_code == 404
    data = response.json()
    assert "detail" in data
    assert "Activity not found" in data["detail"]


def test_signup_missing_email(client):
    """Test signup without email parameter."""
    activity = "Basketball Team"
    response = client.post(f"/activities/{activity}/signup")
    # FastAPI should handle missing query param, but let's check
    # Actually, since email is required in the function, it might 422
    # But in the code, it's not validated, wait, the code uses email: str, so FastAPI requires it
    # In the endpoint: def signup_for_activity(activity_name: str, email: str)
    # So it should be 422 for missing
    assert response.status_code == 422  # Unprocessable Entity


def test_activities_data_integrity(client):
    """Test that activities data remains consistent."""
    response = client.get("/activities")
    data = response.json()

    # Check that all activities have required fields
    for name, details in data.items():
        assert "description" in details
        assert "schedule" in details
        assert "max_participants" in details
        assert "participants" in details
        assert isinstance(details["participants"], list)
        assert len(details["participants"]) <= details["max_participants"]