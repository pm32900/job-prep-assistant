import logging
import sys
from typing import Any
from datetime import datetime
import json

class StructuredFormatter(logging.Formatter):
    """
    Custom formatter that will output logs as JSON for production system
    For ELK, Splunk, CloudWatch
    """

    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }

        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        if hasattr(record, "extra_fields"):
            log_data.update(record.extra_fields)

        return json.dumps(log_data)


class SimpleFormatter(logging.Formatter):
    """
    Simple-Formatter
    """

    def format(self, record: logging.LogRecord) -> str:
        timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
        return f"[{timestamp}] {record.levelname:8s} | {record.name:20s} | {record.getMessage()}"

def setup_logging(debug: bool = False) -> None:
    root_logger = logging.getLogger("job_prep_assistant")
    root_logger.setLevel(logging.DEBUG if debug else logging.INFO)

    root_logger.handlers.clear()

    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(logging.DEBUG if debug else logging.INFO)

    if debug:
        formatter = SimpleFormatter()
    else:
        formatter = StructuredFormatter()

    handler.setFormatter(formatter)
    root_logger.addHandler(handler)

def get_logger(name: str) -> logging.Logger:

    return logging.getLogger(f"job_prep_assistant.{name}")