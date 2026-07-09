from app.config.settings import Settings


def test_cors_origins_accept_comma_separated_environment_value(
    monkeypatch,
) -> None:
    monkeypatch.setenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://localhost:8080",
    )

    settings = Settings()

    assert settings.cors_origins == [
        "http://localhost:5173",
        "http://localhost:8080",
    ]
