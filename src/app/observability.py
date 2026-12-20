import json
import logging
import sys
from collections import Counter, deque
from datetime import UTC, datetime
from math import ceil
from time import perf_counter
from uuid import uuid4

from fastapi import Request


class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps(
            {
                "ts": datetime.fromtimestamp(record.created, UTC).isoformat(),
                "level": record.levelname.lower(),
                "event": record.getMessage(),
                **record.fields,
            },
            ensure_ascii=False,
        )


logger = logging.getLogger("helpdesk")
handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JsonFormatter())
logger.addHandler(handler)
logger.setLevel(logging.INFO)
logger.propagate = False


def log_event(event, level=logging.INFO, **fields):
    logger.log(level, event, extra={"fields": fields})


class Metrics:
    """Accessed only from the server event loop, without suspension points."""

    def __init__(self):
        self.codes = Counter()
        self.durations = deque(maxlen=10000)

    def record(self, status, duration):
        self.codes[status] += 1
        self.durations.append(duration)

    def snapshot(self):
        times = sorted(self.durations)
        return {
            "requests_total": self.codes.total(),
            "errors_total": sum(n for code, n in self.codes.items() if code >= 500),
            "status_codes": dict(self.codes),
            "duration_ms_p95": times[ceil(0.95 * len(times)) - 1] if times else 0,
        }


metrics = Metrics()


async def observe(request: Request, call_next):
    request_id = uuid4().hex
    request.state.request_id = request_id
    start = perf_counter()

    def finish(status, **extra):
        duration = round((perf_counter() - start) * 1000, 3)
        metrics.record(status, duration)
        level = (
            logging.ERROR if status >= 500 else logging.WARNING if status >= 400 else logging.INFO
        )
        log_event(
            "request",
            level,
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            status=status,
            duration_ms=duration,
            **extra,
        )

    try:
        response = await call_next(request)
    except Exception as exc:
        finish(500, exception=type(exc).__name__)
        raise
    response.headers["X-Request-ID"] = request_id
    finish(response.status_code)
    return response
