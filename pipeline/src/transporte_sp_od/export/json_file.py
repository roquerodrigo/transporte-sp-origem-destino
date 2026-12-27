"""Writing one JSON or GeoJSON file."""

from __future__ import annotations

import json
import logging

log = logging.getLogger(__name__)


def write_json(path, payload) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    log.info("wrote %s (%.1f KB)", path.name, path.stat().st_size / 1024)
