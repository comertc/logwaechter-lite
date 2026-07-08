from fastapi.testclient import TestClient

CSV_HEADER = (
    "timestamp,ip_address,event_type,username,endpoint,http_method,http_status,user_agent\n"
)


def test_csv_upload_keeps_valid_rows_and_counts_invalid_rows(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    content = CSV_HEADER + (
        "2026-07-09T10:00:00Z,192.0.2.10,LOGIN_FAILED,user@example.com,"
        "/api/auth/login,POST,401,Mozilla/5.0\n"
        "not-a-date,invalid-ip,OTHER,,/bad,GET,999,broken\n"
    )
    response = client.post(
        "/api/imports/upload",
        headers=auth_headers,
        files={"file": ("events.csv", content, "text/csv")},
    )

    assert response.status_code == 201
    assert response.json()["total_rows"] == 2
    assert response.json()["valid_rows"] == 1
    assert response.json()["invalid_rows"] == 1


def test_upload_rejects_invalid_file_type(client: TestClient, auth_headers: dict[str, str]) -> None:
    response = client.post(
        "/api/imports/upload",
        headers=auth_headers,
        files={"file": ("events.txt", "content", "text/plain")},
    )

    assert response.status_code == 415


def test_upload_rejects_oversized_file(
    client: TestClient, auth_headers: dict[str, str], monkeypatch
) -> None:
    from app.routes import imports

    monkeypatch.setattr(imports.get_settings(), "max_upload_bytes", 10)
    response = client.post(
        "/api/imports/upload",
        headers=auth_headers,
        files={"file": ("events.csv", "x" * 11, "text/csv")},
    )

    assert response.status_code == 413


def test_demo_import_creates_events_and_alerts(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    response = client.post("/api/imports/demo", headers=auth_headers)

    assert response.status_code == 201
    assert response.json()["valid_rows"] > 100
    assert response.json()["alerts_created"] >= 5
