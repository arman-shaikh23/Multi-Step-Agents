"""Structured logging configuration."""

import logging
import sys
from pathlib import Path

from app.config import LOGS_DIR, get_settings


def setup_logging() -> None:
    settings = get_settings()
    log_level = getattr(logging, settings.log_level.upper(), logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    root = logging.getLogger()
    root.setLevel(log_level)

    if not root.handlers:
        console = logging.StreamHandler(sys.stdout)
        console.setFormatter(formatter)
        root.addHandler(console)

    log_files = {
        "app": LOGS_DIR / "app.log",
        "agent": LOGS_DIR / "agent.log",
        "error": LOGS_DIR / "error.log",
        "metrics": LOGS_DIR / "metrics.log",
    }

    for name, path in log_files.items():
        handler = logging.FileHandler(path, encoding="utf-8")
        handler.setFormatter(formatter)
        level = logging.ERROR if name == "error" else log_level
        handler.setLevel(level)
        logging.getLogger(name).addHandler(handler)
        logging.getLogger(name).setLevel(level)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
