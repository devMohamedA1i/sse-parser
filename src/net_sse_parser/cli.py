"""CLI for net-sse-parser."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import parse_sse


def build_parser():
    p = argparse.ArgumentParser(
        prog="net-sse-parser", description="Parse Server-Sent Events from stdin."
    )
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    report = parse_sse(sys.stdin.read())
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for event in report["events"]:
            print(f"{event['type']}: {event['data']} (id={event['id']})")
        print(f"last_event_id={report['last_event_id']} retry_ms={report['retry_ms']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
