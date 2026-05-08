from app.config import Settings


def test_settings_load_defaults() -> None:
    settings = Settings()

    assert settings.APP_NAME
    assert settings.APP_ENV == "local"
    assert settings.API_V1_PREFIX == "/api/v1"
