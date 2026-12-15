"""Server-Sent Events stream parser (incremental, spec-compliant core)."""

from __future__ import annotations


class SseParser:
    def __init__(self):
        self._buffer = ""
        self._event_type = ""
        self._data_lines = []
        self._last_id = ""
        self.retry_ms = None
        self.events = []

    def feed(self, chunk):
        text = (
            chunk.decode("utf-8", errors="replace")
            if isinstance(chunk, (bytes, bytearray))
            else str(chunk)
        )
        self._buffer += text.replace("\r\n", "\n")
        dispatched = []
        while "\n\n" in self._buffer:
            block, self._buffer = self._buffer.split("\n\n", 1)
            event = self._dispatch_block(block)
            if event is not None:
                dispatched.append(event)
        return dispatched

    def _dispatch_block(self, block):
        for line in block.split("\n"):
            if not line or line.startswith(":"):
                continue
            if ":" in line:
                field, value = line.split(":", 1)
                if value.startswith(" "):
                    value = value[1:]
            else:
                field, value = line, ""
            if field == "event":
                self._event_type = value
            elif field == "data":
                self._data_lines.append(value)
            elif field == "id":
                if "\x00" not in value:
                    self._last_id = value
            elif field == "retry" and value.isdigit():
                self.retry_ms = int(value)
        if not self._data_lines:
            self._event_type = ""
            return None
        event = {
            "type": self._event_type or "message",
            "data": "\n".join(self._data_lines),
            "id": self._last_id or None,
        }
        self.events.append(event)
        self._event_type = ""
        self._data_lines = []
        return event

    @property
    def last_event_id(self):
        return self._last_id or None

    def close(self):
        events = []
        if self._buffer.strip():
            event = self._dispatch_block(self._buffer)
            self._buffer = ""
            if event is not None:
                events.append(event)
        return events


def parse_sse(text):
    parser = SseParser()
    events = parser.feed(text)
    events.extend(parser.close())
    return {"events": events, "last_event_id": parser.last_event_id, "retry_ms": parser.retry_ms}
