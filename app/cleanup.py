from __future__ import annotations

import asyncio
import logging
import shutil
import time
from pathlib import Path
from collections.abc import Callable


logger = logging.getLogger(__name__)


def remove_job_directory(job_directory: Path) -> None:
    try:
        shutil.rmtree(job_directory, ignore_errors=False)
    except FileNotFoundError:
        return
    except OSError:
        logger.warning("No se pudo limpiar un directorio temporal")


def remove_stale_directories(
    download_root: Path, max_age_seconds: int, *, protected: set[Path] | None = None
) -> None:
    cutoff = time.time() - max_age_seconds
    try:
        candidates = tuple(download_root.iterdir())
    except FileNotFoundError:
        return

    for candidate in candidates:
        try:
            if candidate in (protected or set()):
                continue
            if candidate.is_dir() and candidate.stat().st_mtime < cutoff:
                remove_job_directory(candidate)
        except OSError:
            logger.warning("No se pudo inspeccionar un directorio temporal")


async def periodic_cleanup(
    download_root: Path,
    *,
    max_age_seconds: int = 3600,
    interval_seconds: int = 300,
    protected_directories: Callable[[], set[Path]] | None = None,
) -> None:
    while True:
        protected = protected_directories() if protected_directories else set()
        await asyncio.to_thread(remove_stale_directories, download_root, max_age_seconds, protected=protected)
        await asyncio.sleep(interval_seconds)
