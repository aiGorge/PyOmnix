"""Settings tests use temporary INI files, never the user's real preferences."""
import subprocess
import sys
from pathlib import Path

from PyQt6.QtCore import QDir, QSettings

from pyomnix.data_process import dialog_directories as directories


def test_categories_persist_across_processes(monkeypatch, tmp_path):
    settings_file = tmp_path / "settings.ini"
    monkeypatch.setattr(directories, "_settings", lambda: QSettings(
        str(settings_file), QSettings.Format.IniFormat
    ))
    categories = ["data_import", "project_import", "data_export", "image_export"]
    for category in categories:
        folder = tmp_path / category
        folder.mkdir()
        directories.remember_directory(category, folder)
    for category in categories:
        assert directories.dialog_path(category) == str(tmp_path / category)
    subprocess.run([
        sys.executable, "-c",
        "import sys; from PyQt6.QtCore import QSettings; "
        "s=QSettings(sys.argv[1], QSettings.Format.IniFormat); "
        "assert s.value('directories/data_import') == sys.argv[2]",
        str(settings_file), str(tmp_path / "data_import"),
    ], check=True)


def test_missing_or_invalid_directory_uses_home(monkeypatch, tmp_path):
    settings = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    monkeypatch.setattr(directories, "_settings", lambda: settings)
    assert Path(directories.dialog_path("data_import")) == Path(QDir.homePath())
    directories.remember_directory("data_import", tmp_path / "removed")
    assert Path(directories.dialog_path("data_import")) == Path(QDir.homePath())
    assert Path(directories.dialog_path("data_import", "figure.png")) == Path(QDir.homePath()) / "figure.png"
    existing_file = tmp_path / "not_a_folder"
    existing_file.write_text("data", encoding="utf-8")
    directories.remember_directory("data_import", existing_file)
    assert Path(directories.dialog_path("data_import")) == Path(QDir.homePath())
