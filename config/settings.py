from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_CONFIG_FILE = PROJECT_ROOT / "config" / "environments.yaml"


class Credentials(BaseModel):
    username: str = ""
    password: str = ""


class RuntimeConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    env: str = "demo"
    base_url: str
    browser: str = "chromium"
    headless: bool = True
    slow_mo: int = 0
    timeout: int = 10000
    navigation_timeout: int = 20000
    retries: int = 1
    workers: int = 2
    record_video: bool = True
    record_trace: bool = True
    screenshot: str = "only-on-failure"
    keep_passed_artifacts: bool = False
    credentials: Credentials = Field(default_factory=Credentials)


def _read_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Environment config file not found: {path}")
    with path.open("r", encoding="utf-8") as file:
        return yaml.safe_load(file) or {}


def _to_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "y", "on"}


def _get_override(pytest_config: Any, option_name: str, env_name: str) -> Any:
    cli_value = pytest_config.getoption(option_name, default=None)
    if cli_value not in (None, ""):
        return cli_value
    env_value = os.getenv(env_name)
    return env_value if env_value not in (None, "") else None


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def load_runtime_config(pytest_config: Any) -> RuntimeConfig:
    yaml_config = _read_yaml(ENV_CONFIG_FILE)
    env_name = _get_override(pytest_config, "--ui-env", "TEST_ENV") or "demo"

    defaults = yaml_config.get("default", {})
    environment_values = yaml_config.get(env_name, {})
    merged = _deep_merge(defaults, environment_values)

    base_url = _get_override(pytest_config, "--ui-base-url", "BASE_URL") or merged.get("base_url")
    if not base_url:
        raise ValueError(f"Missing base_url for environment '{env_name}'")

    browser = (_get_override(pytest_config, "--ui-browser", "BROWSER") or merged.get("browser", "chromium")).lower()
    headless = _to_bool(_get_override(pytest_config, "--ui-headless", "HEADLESS") or merged.get("headless", True))
    slow_mo = int(_get_override(pytest_config, "--ui-slowmo", "SLOW_MO") or merged.get("slow_mo", 0))
    timeout = int(_get_override(pytest_config, "--ui-timeout", "TIMEOUT") or merged.get("timeout", 10000))
    navigation_timeout = int(
        _get_override(pytest_config, "--ui-navigation-timeout", "NAVIGATION_TIMEOUT")
        or merged.get("navigation_timeout", 20000)
    )
    retries = int(_get_override(pytest_config, "--ui-retries", "RETRIES") or merged.get("retries", 1))
    workers = int(_get_override(pytest_config, "--ui-workers", "WORKERS") or merged.get("workers", 2))

    record_video = _to_bool(
        _get_override(pytest_config, "--ui-video", "RECORD_VIDEO") or merged.get("record_video", True)
    )
    record_trace = _to_bool(
        _get_override(pytest_config, "--ui-trace", "RECORD_TRACE") or merged.get("record_trace", True)
    )
    screenshot = (
        _get_override(pytest_config, "--ui-screenshot", "SCREENSHOT_POLICY")
        or merged.get("screenshot", "only-on-failure")
    ).lower()

    credentials = Credentials.model_validate(merged.get("credentials", {}))

    return RuntimeConfig(
        env=env_name,
        base_url=base_url,
        browser=browser,
        headless=headless,
        slow_mo=slow_mo,
        timeout=timeout,
        navigation_timeout=navigation_timeout,
        retries=retries,
        workers=workers,
        record_video=record_video,
        record_trace=record_trace,
        screenshot=screenshot,
        keep_passed_artifacts=_to_bool(merged.get("keep_passed_artifacts", False)),
        credentials=credentials,
    )
