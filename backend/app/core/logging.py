"""Structured logging configuration and in-memory/file log capture for monitoring."""
import logging
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Deque, Dict, List

LOG_BUFFER: Deque[Dict] = deque(maxlen=500)


class MemoryLogHandler(logging.Handler):
    """Captures log records into a circular buffer for the Monitoring dashboard."""

    def emit(self, record: logging.LogRecord) -> None:
        LOG_BUFFER.appendleft(
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "level": record.levelname,
                "logger": record.name,
                "message": self.format(record),
            }
        )


def setup_logging() -> logging.Logger:
    """Configure root and application loggers."""
    log_dir = Path(__file__).resolve().parents[3] / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("mlflow_platform")
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    )

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)

    file_handler = logging.FileHandler(log_dir / "platform.log", encoding="utf-8")
    file_handler.setFormatter(formatter)

    memory_handler = MemoryLogHandler()
    memory_handler.setFormatter(logging.Formatter("%(message)s"))

    logger.addHandler(stream_handler)
    logger.addHandler(file_handler)
    logger.addHandler(memory_handler)
    return logger


def get_recent_logs(limit: int = 100, level: str = None) -> List[Dict]:
    """Return recent captured log entries filtered optionally by level."""
    entries = list(LOG_BUFFER)
    if level:
        entries = [e for e in entries if e["level"].upper() == level.upper()]
    return entries[:limit]


logger = setup_logging()
