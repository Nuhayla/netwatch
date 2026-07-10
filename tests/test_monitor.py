"""
Tests unitaires pour app/monitor.py.
Exécution : pytest -v
Ces tests ne font AUCUN appel réseau réel : ils testent uniquement la
logique pure (parsing, détection du type de cible) et utilisent des mocks
pour simuler les appels système / HTTP.
"""

from unittest.mock import patch, MagicMock

from app.monitor import (
    is_url,
    parse_ping_output,
    check_ping,
    check_http,
    check_target,
)


def test_is_url_detects_http_and_https():
    assert is_url("http://example.com") is True
    assert is_url("https://example.com") is True
    assert is_url("8.8.8.8") is False
    assert is_url("example.com") is False


def test_parse_ping_output_extracts_latency():
    sample = (
        "PING 8.8.8.8 (8.8.8.8) 56(84) bytes of data.\n"
        "64 bytes from 8.8.8.8: icmp_seq=1 ttl=118 time=13.4 ms\n"
    )
    assert parse_ping_output(sample) == 13.4


def test_parse_ping_output_returns_none_when_no_match():
    assert parse_ping_output("Request timeout for icmp_seq 0") is None


@patch("app.monitor.subprocess.run")
def test_check_ping_up(mock_run):
    mock_run.return_value = MagicMock(
        returncode=0,
        stdout="64 bytes from 8.8.8.8: icmp_seq=1 ttl=118 time=10.2 ms\n",
    )
    status, latency = check_ping("8.8.8.8")
    assert status == "up"
    assert latency == 10.2


@patch("app.monitor.subprocess.run")
def test_check_ping_down_on_nonzero_returncode(mock_run):
    mock_run.return_value = MagicMock(returncode=1, stdout="")
    status, latency = check_ping("10.255.255.1")
    assert status == "down"
    assert latency is None


@patch("app.monitor.requests.get")
def test_check_http_up(mock_get):
    mock_get.return_value = MagicMock(status_code=200)
    status, latency = check_http("https://example.com")
    assert status == "up"
    assert latency is not None and latency >= 0


@patch("app.monitor.requests.get")
def test_check_http_down_on_server_error(mock_get):
    mock_get.return_value = MagicMock(status_code=503)
    status, latency = check_http("https://example.com")
    assert status == "down"
    assert latency is None


@patch("app.monitor.check_http")
@patch("app.monitor.check_ping")
def test_check_target_routes_correctly(mock_ping, mock_http):
    mock_ping.return_value = ("up", 5.0)
    mock_http.return_value = ("up", 20.0)

    check_target("8.8.8.8")
    mock_ping.assert_called_once()
    mock_http.assert_not_called()

    check_target("https://example.com")
    mock_http.assert_called_once()
