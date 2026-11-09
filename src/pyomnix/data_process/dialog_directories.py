"""Last-used dialog folders, stored in user settings rather than data folders."""
from pathlib import Path

from PyQt6.QtCore import QDir, QSettings

from ..omnix_logger import get_logger

logger = get_logger(__name__)


def _settings() -> QSettings:
    return QSettings("PyOmnix", "EasyData")


def dialog_path(category: str, filename: str = "") -> str:
    """Use the user's home folder when no valid remembered folder exists."""
    saved = _settings().value(f"directories/{category}", "", type=str)
    directory = Path(saved) if saved else None
    if directory is None or not directory.is_dir():
        directory = Path(QDir.homePath())
    return str(directory / filename) if filename else str(directory)


def remember_directory(category: str, directory: str | Path) -> None:
    settings = _settings()
    settings.setValue(f"directories/{category}", str(Path(directory).resolve()))
    settings.sync()
    if settings.status() != QSettings.Status.NoError:
        # The file operation has already succeeded; report the settings failure separately.
        logger.warning("File operation succeeded, but could not save the last-used folder: %s",
                       settings.status().name)
