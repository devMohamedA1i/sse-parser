import json

from net_sse_parser import SseParser, parse_sse
from net_sse_parser.cli import main

STREAM = (
    ": heartbeat comment\n"
    "event: update\n"
    "id: 42\n"
    'data: {"temp": 21}\n'
    "data: second line\n"
    "\n"
    "retry: 3000\n"
    "\n"
    "data: plain\n"
    "\n"
)


def test_parse_events():
    report = parse_sse(STREAM)
    assert report["events"][0] == {
        "type": "update",
        "data": '{"temp": 21}\nsecond line',
        "id": "42",
    }
    assert report["events"][1]["data"] == "plain"
    assert report["last_event_id"] == "42"
    assert report["retry_ms"] == 3000


def test_incremental_feed():
    parser = SseParser()
    assert parser.feed("data: hel") == []
    events = parser.feed("lo\n\n")
    assert events[0]["data"] == "hello"
    assert parser.feed(b"data: bytes\n\n")[0]["data"] == "bytes"


def test_cli(monkeypatch, capsys):
    import io

    monkeypatch.setattr("sys.stdin", io.StringIO(STREAM))
    assert main(["--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["events"][0]["id"] == "42"
