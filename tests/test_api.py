import requests
import time
from datetime import datetime, timedelta, timezone

from tests import conftest

BASE_URL = conftest.BASE_URL


def test_health_endpoint_returns_healthy():
    """Tests that the health check works correctly"""

    # GET-Anfrage senden
    response = requests.get(f"{BASE_URL}/api/health")

    # Statuscode prüfen
    assert response.status_code == 200

    # JSON-Antwort prüfen
    data = response.json()
    assert data["status"] == "healthy"


def create_test_user():
    """Registers a user and returns the user data"""

    username = f"testuser_{int(time.time() * 1000)}"
    password = "Test123!"

    response = requests.post(
        f"{BASE_URL}/api/auth/register",
        json={"username": username, "password": password},
    )

    assert response.status_code == 201

    return username, password


def get_auth_token():
    """Registers a user and returns the jwt"""

    username, password = create_test_user()

    response = requests.post(
        f"{BASE_URL}/api/auth/login", json={"username": username, "password": password}
    )

    assert response.status_code == 200

    data = response.json()
    assert "access_token" in data

    return data["access_token"]


def test_register_user_creates_new_user():
    """Tests that a new user can be registered."""

    username = f"testuser_{int(time.time() * 1000)}"

    response = requests.post(
        f"{BASE_URL}/api/auth/register",
        json={"username": username, "password": "Test123!"},
    )

    assert response.status_code == 201

    data = response.json()

    assert "user" in data
    assert data["user"]["username"] == username


def test_login_returns_jwt_token():
    """Tests that login returns a valid JWT access token."""

    username, password = create_test_user()

    response = requests.post(
        f"{BASE_URL}/api/auth/login", json={"username": username, "password": password}
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert len(data["access_token"]) > 0


def test_create_public_event_requires_auth_and_succeeds_with_token():
    """Tests that creating an event requires authentication."""

    token = get_auth_token()

    event_data = {
        "title": "Pytest Test Event",
        "description": "Eine Testveranstaltung",
        "date": (datetime.now(timezone.utc) + timedelta(days=7)).isoformat(),
        "location": "Berlin",
        "capacity": 50,
        "is_public": True,
    }

    # Ohne Token darf kein Event erstellt werden
    response = requests.post(f"{BASE_URL}/api/events", json=event_data)

    assert response.status_code == 401

    # Mit gültigem JWT-Token Event erstellen
    response = requests.post(
        f"{BASE_URL}/api/events",
        json=event_data,
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 201

    data = response.json()

    assert data["title"] == event_data["title"]
    assert data["description"] == event_data["description"]
    assert data["location"] == event_data["location"]
    assert data["capacity"] == event_data["capacity"]


def test_rsvp_to_public_event():
    """Tests that a user can RSVP to a public event."""

    token = get_auth_token()

    # Zuerst eine öffentliche Veranstaltung erstellen
    event_data = {
        "title": "Public RSVP Test Event",
        "description": "Test für die Veranstaltungsanmeldung",
        "date": (datetime.now(timezone.utc) + timedelta(days=7)).isoformat(),
        "location": "Potsdam",
        "capacity": 20,
        "is_public": True,
    }

    event_response = requests.post(
        f"{BASE_URL}/api/events",
        json=event_data,
        headers={"Authorization": f"Bearer {token}"},
    )

    assert event_response.status_code == 201

    event = event_response.json()
    event_id = event["id"]

    # Zur öffentlichen Veranstaltung anmelden
    response = requests.post(
        f"{BASE_URL}/api/rsvps/event/{event_id}", json={"attending": True}
    )

    assert response.status_code == 201

    data = response.json()

    assert data["event_id"] == event_id
    assert data["attending"] is True


def test_register_duplicate_username():
    """Tests that duplicate usernames are rejected."""

    username = f"duplicate_{int(time.time() * 1000)}"
    password = "Test123!"

    user_data = {"username": username, "password": password}

    # Erste Registrierung
    response1 = requests.post(f"{BASE_URL}/api/auth/register", json=user_data)

    assert response1.status_code == 201

    # Zweite Registrierung mit denselben Daten
    response2 = requests.post(f"{BASE_URL}/api/auth/register", json=user_data)

    assert response2.status_code == 400

    data = response2.json()
    assert data["error"] == "Username already exists"


def test_create_event_without_authentication():
    """Tests that creating an event without a JWT token is rejected."""

    event_data = {
        "title": "Unauthorized Test Event",
        "description": "This event should not be created",
        "date": (datetime.now(timezone.utc) + timedelta(days=7)).isoformat(),
        "location": "Berlin",
        "capacity": 20,
        "is_public": True,
    }

    # POST-Anfrage ohne JWT-Token
    response = requests.post(f"{BASE_URL}/api/events", json=event_data)

    assert response.status_code == 401


def test_rsvp_private_event_without_authentication():
    """Tests that RSVP to a private event requires authentication."""

    token = get_auth_token()

    # Nicht-öffentliche Veranstaltung erstellen
    event_data = {
        "title": "Private Test Event",
        "description": "Private event for testing",
        "date": (datetime.now(timezone.utc) + timedelta(days=7)).isoformat(),
        "location": "Potsdam",
        "capacity": 20,
        "is_public": False,
    }

    event_response = requests.post(
        f"{BASE_URL}/api/events",
        json=event_data,
        headers={"Authorization": f"Bearer {token}"},
    )

    assert event_response.status_code == 201

    event_id = event_response.json()["id"]

    # RSVP ohne Authentifizierung
    response = requests.post(
        f"{BASE_URL}/api/rsvps/event/{event_id}", json={"attending": True}
    )

    assert response.status_code == 401

    data = response.json()
    assert data["error"] == "Authentication required for this event"
