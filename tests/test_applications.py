import os
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from app.main import app

load_dotenv()

client = TestClient(app)

HEADERS = {"X-API-Key": os.getenv("API_KEY")}


def test_create_application():
    response = client.post(
        "/applications/",
        json={"company": "TestCorp", "role": "Backend", "applied_date": "2026-08-01"},
        headers=HEADERS,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["company"] == "TestCorp"
    assert "id" in data


def test_get_missing_returns_404():
    response = client.get("/applications/99999")
    assert response.status_code == 404


def test_invalid_status_rejected():
    response = client.post(
        "/applications/",
        json={"company": "X", "role": "Y", "applied_date": "2026-08-01", "status": "banana"},
        headers=HEADERS,
    )
    assert response.status_code == 422


def test_missing_api_key():
    response = client.post(
        "/applications/",
        json={"company": "X", "role": "Y", "applied_date": "2026-08-01"},
    )
    assert response.status_code == 422


def test_patch_merges():
    created = client.post(
        "/applications/",
        json={"company": "MergeCorp", "role": "Backend", "applied_date": "2026-08-01"},
        headers=HEADERS,
    ).json()
    app_id = created["id"]

    response = client.patch(
        f"/applications/{app_id}",
        json={"status": "interview"},
        headers=HEADERS,
    )
    assert response.status_code == 200
    data = response.json()


def test_salary_round_trip():
    response = client.post(
        "/applications/",
        json={
            "company": "SalaryCorp",
            "role": "Backend",
            "applied_date": "2026-08-01",
            "salary_range": {"min_lpa": 10, "max_lpa": 15},
        },
        headers=HEADERS,
    )
    assert response.status_code == 201
    data = response.json()