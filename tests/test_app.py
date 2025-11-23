import json

import pytest

from app.main import create_app


@pytest.fixture()
def client():
    app = create_app()
    app.config.update({"TESTING": True})
    with app.test_client() as client:
        yield client


def test_create_and_retrieve_space(client):
    response = client.post(
        "/spaces",
        data=json.dumps(
            {
                "name": "Times Square Billboard",
                "location": "New York, NY",
                "capacity": 250000,
                "price_per_day": 2000,
                "description": "Prime billboard near central plaza.",
                "host_contact": "host@example.com",
                "features": ["digital", "24/7"],
            }
        ),
        content_type="application/json",
    )
    assert response.status_code == 201
    created = response.get_json()
    space_id = created["id"]

    detail_response = client.get(f"/spaces/{space_id}")
    assert detail_response.status_code == 200
    fetched = detail_response.get_json()
    assert fetched["name"] == "Times Square Billboard"


def test_list_spaces_with_filters(client):
    client.post(
        "/spaces",
        data=json.dumps(
            {
                "name": "Mall Atrium",
                "location": "Boston, MA",
                "capacity": 10000,
                "price_per_day": 500,
                "description": "Atrium kiosk placement.",
                "host_contact": "mall@example.com",
                "features": ["indoor"],
            }
        ),
        content_type="application/json",
    )
    client.post(
        "/spaces",
        data=json.dumps(
            {
                "name": "Airport Signage",
                "location": "Boston, MA",
                "capacity": 75000,
                "price_per_day": 1500,
                "description": "High foot traffic near security.",
                "host_contact": "airport@example.com",
                "features": ["digital"],
            }
        ),
        content_type="application/json",
    )

    response = client.get("/spaces?location=Boston&min_capacity=50000")
    assert response.status_code == 200
    spaces = response.get_json()["spaces"]
    assert len(spaces) == 1
    assert spaces[0]["name"] == "Airport Signage"


def test_create_booking(client):
    space_response = client.post(
        "/spaces",
        data=json.dumps(
            {
                "name": "Stadium Banner",
                "location": "Chicago, IL",
                "capacity": 50000,
                "price_per_day": 1200,
                "description": "Sideline banner space.",
                "host_contact": "stadium@example.com",
                "features": ["outdoor"],
            }
        ),
        content_type="application/json",
    )
    space_id = space_response.get_json()["id"]

    booking_response = client.post(
        f"/spaces/{space_id}/bookings",
        data=json.dumps(
            {
                "advertiser_name": "Acme Co",
                "campaign_name": "Summer Launch",
                "start_date": "2024-06-01",
                "end_date": "2024-06-15",
                "budget": 10000,
            }
        ),
        content_type="application/json",
    )
    assert booking_response.status_code == 201
    booking = booking_response.get_json()
    assert booking["space_id"] == space_id

    list_response = client.get("/bookings?advertiser=Acme")
    assert list_response.status_code == 200
    bookings = list_response.get_json()["bookings"]
    assert len(bookings) == 1
    assert bookings[0]["campaign_name"] == "Summer Launch"


def test_reject_invalid_space_payload(client):
    response = client.post(
        "/spaces",
        data=json.dumps({"name": "Missing fields"}),
        content_type="application/json",
    )
    assert response.status_code == 400
    assert "Missing fields" in response.get_json()["error"]

    response = client.post(
        "/spaces",
        data=json.dumps(
            {
                "name": "Invalid capacity",
                "location": "Anywhere",
                "capacity": -5,
                "price_per_day": 100,
                "description": "",
                "host_contact": "test@example.com",
            }
        ),
        content_type="application/json",
    )
    assert response.status_code == 400
    assert "positive" in response.get_json()["error"]


def test_reject_invalid_booking_budget(client):
    space_response = client.post(
        "/spaces",
        data=json.dumps(
            {
                "name": "Concert Hall", 
                "location": "NYC",
                "capacity": 1000,
                "price_per_day": 5000,
                "description": "",
                "host_contact": "concert@example.com",
            }
        ),
        content_type="application/json",
    )
    space_id = space_response.get_json()["id"]

    booking_response = client.post(
        f"/spaces/{space_id}/bookings",
        data=json.dumps(
            {
                "advertiser_name": "Bad Budget",
                "campaign_name": "Test",
                "start_date": "2024-01-01",
                "end_date": "2024-01-02",
                "budget": -1,
            }
        ),
        content_type="application/json",
    )

    assert booking_response.status_code == 400
    assert "positive" in booking_response.get_json()["error"]
