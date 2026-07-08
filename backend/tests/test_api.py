from fastapi.testclient import TestClient


def _register(client: TestClient, email: str) -> dict[str, str]:
    response = client.post(
        "/api/auth/register",
        json={
            "email": email,
            "password": "strong-test-password",
            "password_confirmation": "strong-test-password",
        },
    )
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_event_list_is_paginated_and_filterable(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    client.post("/api/imports/demo", headers=auth_headers)

    response = client.get(
        "/api/events?event_type=LOGIN_FAILED&page=1&page_size=5",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["total"] == 10
    assert len(response.json()["items"]) == 5
    assert all(item["event_type"] == "LOGIN_FAILED" for item in response.json()["items"])


def test_dashboard_summary_reports_imported_data(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    imported = client.post("/api/imports/demo", headers=auth_headers).json()

    response = client.get("/api/dashboard/summary", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["total_events"] == imported["valid_rows"]
    assert response.json()["failed_logins"] == 10
    assert response.json()["high_alerts"] >= 2
    assert response.json()["recent_alerts"]


def test_alert_status_can_be_updated(client: TestClient, auth_headers: dict[str, str]) -> None:
    client.post("/api/imports/demo", headers=auth_headers)
    alert_id = client.get("/api/alerts", headers=auth_headers).json()[0]["id"]

    response = client.patch(
        f"/api/alerts/{alert_id}/status",
        headers=auth_headers,
        json={"status": "REVIEWED"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "REVIEWED"


def test_detection_rules_are_read_only_and_available(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    response = client.get("/api/detection-rules", headers=auth_headers)

    assert response.status_code == 200
    assert len(response.json()) == 6
    assert {rule["code"] for rule in response.json()} >= {
        "MULTIPLE_FAILED_LOGINS",
        "HIGH_REQUEST_VOLUME",
    }


def test_user_cannot_access_another_users_import(client: TestClient) -> None:
    first_user = _register(client, "first@example.com")
    second_user = _register(client, "second@example.com")
    import_id = client.post("/api/imports/demo", headers=first_user).json()["id"]

    response = client.get(f"/api/imports/{import_id}", headers=second_user)

    assert response.status_code == 404


def test_user_cannot_access_another_users_alert(client: TestClient) -> None:
    first_user = _register(client, "first@example.com")
    second_user = _register(client, "second@example.com")
    client.post("/api/imports/demo", headers=first_user)
    alert_id = client.get("/api/alerts", headers=first_user).json()[0]["id"]

    assert client.get(f"/api/alerts/{alert_id}", headers=second_user).status_code == 404
    assert (
        client.patch(
            f"/api/alerts/{alert_id}/status",
            headers=second_user,
            json={"status": "DISMISSED"},
        ).status_code
        == 404
    )


def test_user_event_list_excludes_other_users_data(client: TestClient) -> None:
    first_user = _register(client, "first@example.com")
    second_user = _register(client, "second@example.com")
    client.post("/api/imports/demo", headers=first_user)

    response = client.get("/api/events", headers=second_user)

    assert response.status_code == 200
    assert response.json()["total"] == 0
