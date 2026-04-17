from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from utils.logger import get_logger
from utils.path_helper import PROJECT_ROOT, TEST_DATA_DIR


logger = get_logger(__name__)


def _get_request_path(request: Any) -> Path:
    return Path(str(getattr(request.node, "path", request.node.fspath)))


def _get_case_name(request: Any) -> str:
    return getattr(request.node, "originalname", None) or request.node.name


def _resolve_data_file(request: Any) -> Path:
    test_file = _get_request_path(request)
    test_relative_path = test_file.relative_to(PROJECT_ROOT / "tests")
    return TEST_DATA_DIR / test_relative_path.with_suffix(".yaml")


def load_case_data(request: Any) -> dict[str, Any]:
    data_file = _resolve_data_file(request)
    case_name = _get_case_name(request)

    if not data_file.exists():
        logger.info("No data file found for %s", case_name)
        return {}

    with data_file.open("r", encoding="utf-8") as file:
        content = yaml.safe_load(file) or {}

    if not isinstance(content, dict):
        raise ValueError(f"Data file must contain a mapping: {data_file}")

    case_data = content.get(case_name, {})
    if not case_data:
        logger.info("No data found for case %s in %s", case_name, data_file)
        return {}

    if not isinstance(case_data, dict):
        raise ValueError(f"Case data must be a mapping: {data_file} -> {case_name}")

    return case_data
