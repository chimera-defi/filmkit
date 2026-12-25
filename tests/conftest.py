import socket
import pytest

_FAKE = {"x", "ok", "u", "up", "example.test", "example.com", "example.org", "cdn.example"}

@pytest.fixture(autouse=True)
def _fast_fake_dns(monkeypatch):
    real = socket.getaddrinfo
    def gai(host, port, *a, **k):
        name = host.lower().rstrip(".") if isinstance(host, str) else ""
        if name in _FAKE:
            raise socket.gaierror(socket.EAI_NONAME, "fake test host")
        return real(host, port, *a, **k)
    monkeypatch.setattr(socket, "getaddrinfo", gai)
