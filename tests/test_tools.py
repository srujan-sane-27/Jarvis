import asyncio
import requests
from src.tools.system_tool import system_tool
from src.tools.news_tool import news_tool


def test_system_telemetry():
    result = asyncio.run(system_tool.get_system_telemetry())
    assert "CPU Load" in result
    assert "Memory" in result


def test_weather_parsing(monkeypatch):
    class FakeResponse:
        status_code = 200
        text = "London: ⛅️ +15°C"

        def raise_for_status(self):
            pass

    monkeypatch.setattr(requests, "get", lambda *args, **kwargs: FakeResponse())
    result = asyncio.run(news_tool.get_weather("London"))
    assert "London" in result or "Weather" in result or "15" in result
