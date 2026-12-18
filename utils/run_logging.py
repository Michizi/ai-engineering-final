"""Run logging for agent and tool activity."""

from __future__ import annotations

import logging
from datetime import datetime
from pathlib import Path
from uuid import uuid4


LOG_DIR = Path(__file__).resolve().parent.parent / "logs"


def create_run_logger() -> tuple[logging.Logger, str, Path]:
    """Create a console and file logger for one planning run."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    run_id = datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + uuid4().hex[:6]
    log_path = LOG_DIR / "planner.log"

    logger = logging.getLogger(f"ai_project_planner.{run_id}")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger, run_id, log_path


def log_adk_event(logger: logging.Logger, event, seen_agents: set[str]) -> None:
    """Log agent activity and function/tool calls from an ADK event.

    Only names and event types are logged; prompts, model responses,
    credentials and tool arguments are deliberately excluded.
    """
    author = getattr(event, "author", None)
    if author and author not in {"user", "system"} and author not in seen_agents:
        seen_agents.add(author)
        logger.info("[AGENT ACTIVE] %s", author)

    content = getattr(event, "content", None)
    parts = getattr(content, "parts", None) or []

    for part in parts:
        function_call = getattr(part, "function_call", None)
        if function_call:
            name = getattr(function_call, "name", None) or "unknown"
            logger.info("[TOOL CALL] %s", name)

        function_response = getattr(part, "function_response", None)
        if function_response:
            name = getattr(function_response, "name", None) or "unknown"
            logger.info("[TOOL RESULT] %s returned a response", name)

    actions = getattr(event, "actions", None)
    transfer_to = getattr(actions, "transfer_to_agent", None) if actions else None
    if transfer_to:
        logger.info("[AGENT TRANSFER] to %s", transfer_to)
