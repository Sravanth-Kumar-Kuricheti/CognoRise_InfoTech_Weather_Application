import pytest

import main


def test_missing_api_key(monkeypatch):
    monkeypatch.setattr(main, "API_KEY", "")
    with pytest.raises(RuntimeError, match="API key missing"):
        main.get_weather("London")


def test_empty_city(monkeypatch):
    monkeypatch.setattr(main, "API_KEY", "test-key")
    with pytest.raises(ValueError, match="City name cannot be empty"):
        main.get_weather("   ")


def test_weather_request(monkeypatch):
    monkeypatch.setattr(main, "API_KEY", "test-key")

    class Response:
        status_code = 200

        def raise_for_status(self):
            return None

        def json(self):
            return {"name": "London"}

    monkeypatch.setattr(
        main.requests,
        "get",
        lambda url, params, timeout: Response(),
    )

    result = main.get_weather("London", "metric")

    assert result["name"] == "London"


def test_rejected_api_key(monkeypatch):
    monkeypatch.setattr(main, "API_KEY", "bad-key")

    class Response:
        status_code = 401

    monkeypatch.setattr(
        main.requests,
        "get",
        lambda url, params, timeout: Response(),
    )

    with pytest.raises(RuntimeError, match="API key rejected"):
        main.get_weather("London")
