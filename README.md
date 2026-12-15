# net-sse-parser

Spec-compliant Server-Sent Events stream parser with incremental feeding, multi-line data, Last-Event-ID, and retry tracking. A Python package for networking, protocols, proxies, and parsers that runs locally, with a test suite designed to pass completely offline.

## Problem

SSE looks trivial until comments, CRLF, split chunks, and retry directives matter. This parser implements the wire rules properly and can be fed arbitrarily chunked input.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Parse an SSE stream from stdin:

```bash
cat events.sse | net-sse-parser --json
```

3. Python incremental API:

```bash
python3 -c "from net_sse_parser import SseParser; p=SseParser(); print(p.feed('data: hi\n\n'))"
```

## Architecture

Fields parse per spec: leading space stripped once, comments ignored, multi-line `data` joined with newlines, dispatch on blank line, `id` persists as Last-Event-ID (NUL-containing ids ignored), `retry` must be digits. CRLF and CR normalize to LF.

## Usage

```python
from net_sse_parser import parse_sse

report = parse_sse(stream_text)
print(report["events"])
```

CLI flags: `--json` (raw SSE read from stdin).

## License

Apache-2.0. See [LICENSE](LICENSE).
