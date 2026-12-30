#!/usr/bin/env python3
"""Provenance DAG recording stage.

Reads the ``provenance:`` block from ``docs/manuscript/config.yaml`` and, when
enabled, records a provenance node for the current pipeline run to the
content-addressed DAG store via the shared ``infrastructure.provenance``
store — the same store class every other provenance-recording surface in
this repo uses, so all projects' DAG files share one on-disk schema.

Consumed by: config.yaml ``provenance:`` block.
See: infrastructure/provenance/config.py, infrastructure/provenance/store.py
"""

# ruff: noqa: N999  # The pipeline calls this stage by its numbered filename.
from __future__ import annotations

import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR / "_template_resources"))

try:
    from infrastructure.core.logging.utils import get_logger
    from infrastructure.provenance import Provenance, RunNode
    from infrastructure.provenance.config import load_provenance_config
except ImportError as _exc:  # pragma: no cover - vendored infra guard
    sys.stderr.write(
        "09_provenance_record: cannot import infrastructure "
        f"({_exc}); expected the vendored mirror at _template_resources/infrastructure/\n"
    )
    raise SystemExit(2) from None

logger = get_logger(__name__)


def main() -> int:
    """CLI entry point."""
    cfg = load_provenance_config(PROJECT_DIR)

    if not cfg.enabled:
        logger.info("[skip] provenance disabled in config — set provenance.enabled: true to record")
        return 0

    store_path = cfg.dag_path(PROJECT_DIR)
    store = Provenance.with_path(store_path.parent, filename=store_path.name)
    run = store.record(RunNode.create(label="Pipeline Run", command="pipeline_run"))
    logger.info(f"Provenance node recorded: {run.node_id[:12]}… → {store_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
