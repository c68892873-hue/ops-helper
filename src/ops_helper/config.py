"""Load the list of targets from a JSON file."""

from __future__ import annotations

import json
from pathlib import Path

from .checks import Target


class ConfigError(ValueError):
    pass


def load_targets(path: Path, tag: str | None = None) -> list[Target]:
    try:
        data = json.loads(Path(path).read_text())
    except FileNotFoundError as e:
        raise ConfigError(f"{path}: no such file") from e
    except json.JSONDecodeError as e:
        raise ConfigError(f"{path}: invalid JSON ({e})") from e

    defaults = data.get("defaults", {})
    targets = []
    for i, raw in enumerate(data.get("targets", [])):
        merged = {**defaults, **raw}
        if "name" not in merged or "url" not in merged:
            raise ConfigError(f"{path}: target #{i + 1} needs name and url")
        targets.append(
            Target(
                name=merged["name"],
                url=merged["url"],
                expect_status=int(merged.get("expect_status", 200)),
                timeout_s=float(merged.get("timeout_s", 5.0)),
                cert_warn_days=int(merged.get("cert_warn_days", 21)),
                tags=list(merged.get("tags", [])),
            )
        )
    if tag:
        targets = [t for t in targets if tag in t.tags]
    return targets
