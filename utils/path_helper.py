from __future__ import annotations

import os
import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG_DIR = PROJECT_ROOT / "config"
TEST_DATA_DIR = PROJECT_ROOT / "test_data"
REPORTS_DIR = PROJECT_ROOT / "reports"
SCREENSHOTS_DIR = REPORTS_DIR / "screenshots"
TRACES_DIR = REPORTS_DIR / "traces"
VIDEOS_DIR = REPORTS_DIR / "videos"
ALLURE_RESULTS_DIR = REPORTS_DIR / "allure-results"
LOGS_DIR = PROJECT_ROOT / "logs"


def ensure_runtime_directories() -> None:
    for directory in (
        TEST_DATA_DIR,
        REPORTS_DIR,
        SCREENSHOTS_DIR,
        TRACES_DIR,
        VIDEOS_DIR,
        ALLURE_RESULTS_DIR,
        LOGS_DIR,
    ):
        directory.mkdir(parents=True, exist_ok=True)


def sanitize_nodeid(nodeid: str) -> str:
    value = nodeid.replace("::", "__").replace("/", "_").replace("\\", "_")
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", value)


def current_worker_id() -> str:
    return os.getenv("PYTEST_XDIST_WORKER", "gw0")


def build_artifact_path(directory: Path, nodeid: str, suffix: str, browser: str) -> Path:
    filename = f"{sanitize_nodeid(nodeid)}__{current_worker_id()}__{browser}{suffix}"
    return directory / filename
