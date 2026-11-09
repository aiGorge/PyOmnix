"""Static plotting uses immutable input snapshots and guarded image exports."""
import os
from io import BytesIO

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import matplotlib as mpl
import numpy as np
import pandas as pd
import pytest
from PIL import Image
from PyQt6 import QtCore, QtWidgets as Q

from pyomnix.data_process.static_plot_gui import StaticPlotWindow
from pyomnix.data_process import dialog_directories as directories


@pytest.fixture(autouse=True)
def isolated_directory_settings(monkeypatch, tmp_path):
    monkeypatch.setattr(directories, "_settings", lambda: QtCore.QSettings(
        str(tmp_path / "settings.ini"), QtCore.QSettings.Format.IniFormat
    ))


@pytest.fixture
def editor(monkeypatch):
    app = Q.QApplication.instance() or Q.QApplication([])
    monkeypatch.setattr(Q.QMessageBox, "warning", lambda *a: None)
    frame = pd.DataFrame({"B": [0., 2., 1.], "R": [3., 4., 5.]})
    window = StaticPlotWindow([("first", frame), ("second", frame * 2)], "B", "R", set())
    yield window, frame
    window.close()
    window.deleteLater()
    app.processEvents()


def test_snapshot_order_init_canvas_and_style_isolation(editor, monkeypatch):
    window, frame = editor
    from pyomnix.data_process.data_manipulator import DataManipulator
    original = DataManipulator.init_canvas
    calls = []

    def record(*a, **kw):
        calls.append((a, kw))
        return original(*a, **kw)

    monkeypatch.setattr(DataManipulator, "init_canvas", record)
    before = mpl.rcParams.copy()
    frame.loc[0, "B"] = 999
    assert window.apply_preview()
    assert calls[0][0] == (1, 1, 12., 9.)
    assert calls[0][1]["lines_per_fig"] == 2
    np.testing.assert_array_equal(window.figure.axes[0].lines[0].get_xdata(), [0, 2, 1])
    for key in ["font.family", "font.size", "text.usetex", "axes.facecolor"]:
        assert mpl.rcParams[key] == before[key]


def test_size_export_formats_and_window_resize(editor, tmp_path):
    window, _ = editor
    window.controls["width"].setValue(12.7)
    window.controls["height"].setValue(10.16)
    assert window.apply_preview()
    window.show()
    window.resize(1500, 950)
    Q.QApplication.processEvents()
    np.testing.assert_allclose(window.figure.get_size_inches(), [5, 4])
    for suffix in ["png", "pdf", "svg", "jpg", "jpeg"]:
        path = tmp_path / ("figure." + suffix)
        assert window.save_to(path)
        assert path.stat().st_size > 100
    with Image.open(tmp_path / "figure.png") as image:
        assert image.size == (1500, 1200)
    with Image.open(tmp_path / "figure.jpg") as image:
        assert image.format == "JPEG" and image.size == (1500, 1200)
    assert (tmp_path / "figure.pdf").read_bytes().startswith(b"%PDF")
    svg = (tmp_path / "figure.svg").read_text(encoding="utf-8")
    assert 'width="360pt"' in svg and 'height="288pt"' in svg


def test_pending_controls_applied_and_zoom_synchronizes(editor, tmp_path):
    window, _ = editor
    assert window.apply_preview()
    ax = window.figure.axes[0]
    ax.set_xlim(.5, 1.5)
    assert float(window.controls["xmin"].text()) == .5
    assert float(window.controls["xmax"].text()) == 1.5
    window.controls["ylabel"].setText("Resistance (ohm)")
    assert window.save_to(tmp_path / "figure.svg")
    assert window.figure.axes[0].get_ylabel() == "Resistance (ohm)"
    np.testing.assert_allclose(window.figure.axes[0].get_xlim(), [.5, 1.5])


@pytest.mark.parametrize("key,value", [("xscale", "log"), ("xmin", "nan"),
                                       ("xstep", "-1"), ("xmax", "-100")])
def test_invalid_controls_preserve_previous_preview_and_prevent_export(editor, tmp_path, key, value):
    window, _ = editor
    assert window.apply_preview()
    original = window.figure
    control = window.controls[key]
    if isinstance(control, Q.QComboBox):
        control.setCurrentText(value)
    else:
        control.setText(value)
    assert not window.save_to(tmp_path / "invalid.png")
    assert window.figure is original
    assert not (tmp_path / "invalid.png").exists()


def test_curve_controls_order_visibility_and_reset(editor):
    window, _ = editor
    window.controls["mode"].setCurrentText("line + markers")
    window.table.item(0, 1).setText("Custom")
    window.table.item(0, 2).setText("red")
    window.table.item(0, 4).setText("2.5")
    window.table.selectRow(0)
    window._move_curve(1)
    assert window.apply_preview()
    lines = window.figure.axes[0].lines
    assert [line.get_label() for line in lines] == ["second", "Custom"]
    assert lines[1].get_linewidth() == 2.5 and lines[1].get_color() == "red"
    window.table.item(0, 0).setCheckState(QtCore.Qt.CheckState.Unchecked)
    assert window.apply_preview()
    assert len(window.figure.axes[0].lines) == 1
    window.restore_defaults()
    assert window.apply_preview()
    assert [line.get_label() for line in window.figure.axes[0].lines] == ["first", "second"]


@pytest.mark.parametrize("values", [[1., np.nan, 3.], [1., np.inf, 3.], [1., "bad", 3.]])
def test_invalid_data_is_reported_not_silently_removed(editor, values, monkeypatch):
    window, _ = editor
    errors = []
    monkeypatch.setattr(Q.QMessageBox, "warning", lambda *a: errors.append(a[-1]))
    window.datasets[0] = ("first", pd.Series(values), pd.Series([1., 2., 3.]))
    assert not window.apply_preview()
    assert errors and "first" in errors[0] and "X" in errors[0]


def test_full_resolution_path_is_not_simplified(editor):
    window, _ = editor
    x = pd.Series(np.linspace(0, 1, 501))
    window.datasets[0] = ("first", x, x * x)
    assert window.apply_preview()
    line = window.figure.axes[0].lines[0]
    assert len(line.get_xdata()) == 501
    assert not line.get_path().should_simplify


def test_source_file_and_existing_output_protection_including_toolbar(editor, tmp_path, monkeypatch):
    window, _ = editor
    source = tmp_path / "input.png"
    source.write_bytes(b"not an image, must stay unchanged")
    window.source_paths.add(source.resolve())
    before = (source.read_bytes(), source.stat().st_mtime_ns)
    with pytest.raises(ValueError, match="Input files"):
        window.save_to(source)
    existing = tmp_path / "existing.svg"
    existing.write_bytes(b"original")
    with pytest.raises(FileExistsError):
        window.save_to(existing)
    assert existing.read_bytes() == b"original"
    monkeypatch.setattr(Q.QFileDialog, "getSaveFileName", lambda *a: (str(source), ""))
    errors = []
    monkeypatch.setattr(Q.QMessageBox, "critical", lambda *a: errors.append(a[-1]))
    window.toolbar.save_figure()
    assert errors and "Input files" in errors[0]
    assert (source.read_bytes(), source.stat().st_mtime_ns) == before


def test_image_directory_remembered_after_save_and_reused_on_cancel(editor, tmp_path, monkeypatch):
    window, _ = editor
    folder = tmp_path / "images"
    folder.mkdir()
    assert window.save_to(folder / "figure.pdf")
    assert directories.dialog_path("image_export") == str(folder)
    assert not directories._settings().contains("directories/data_export")
    seen = []

    def cancel(*args):
        seen.append(args[2])
        return "", ""

    monkeypatch.setattr(Q.QFileDialog, "getSaveFileName", cancel)
    window.export_image()
    assert seen == [str(folder / "figure.pdf")]
    assert directories.dialog_path("image_export") == str(folder)


@pytest.mark.parametrize("fmt,filter_text", [
    ("jpg", "JPEG image (*.jpg *.jpeg)"), ("png", "PNG image (*.png)"),
    ("pdf", "PDF document (*.pdf)"),
])
def test_export_dialog_offers_all_formats_and_honors_selection(editor, tmp_path, monkeypatch, fmt, filter_text):
    window, _ = editor
    assert [window.controls["format"].itemText(i) for i in range(3)] == ["pdf", "png", "jpg"]

    def choose(*args):
        assert "*.jpg" in args[3] and "*.png" in args[3] and "*.pdf" in args[3]
        return str(tmp_path / "chosen.pdf"), filter_text

    monkeypatch.setattr(Q.QFileDialog, "getSaveFileName", choose)
    window.export_image()
    assert (tmp_path / f"chosen.{fmt}").is_file()
    if fmt != "pdf":
        assert not (tmp_path / "chosen.pdf").exists()


def test_jpeg_uses_white_background_when_transparency_enabled(editor, tmp_path):
    window, _ = editor
    window.controls["transparent"].setChecked(True)
    assert window.save_to(tmp_path / "white.jpg")
    with Image.open(tmp_path / "white.jpg") as image:
        assert image.mode == "RGB" and image.getpixel((0, 0)) == (255, 255, 255)


def test_context_copy_is_full_resolution_png_without_file_or_settings_writes(editor, tmp_path, monkeypatch):
    window, _ = editor
    captured = []

    class Clipboard:
        def setMimeData(self, mime):
            captured.append(mime)

    monkeypatch.setattr(Q.QApplication, "clipboard", lambda: Clipboard())
    monkeypatch.setattr(Q.QMenu, "exec", lambda menu, pos: menu.actions()[0])
    window.controls["width"].setValue(12.7)
    window.controls["height"].setValue(10.16)
    window.controls["transparent"].setChecked(True)
    assert window.apply_preview()
    window.controls["ylabel"].setText("Latest label")
    before = set(tmp_path.iterdir())
    window.canvas.customContextMenuRequested.emit(QtCore.QPoint(10, 10))
    assert len(captured) == 1
    mime = captured[0]
    assert mime.hasImage() and mime.hasFormat("image/png") and not mime.hasUrls()
    with Image.open(BytesIO(bytes(mime.data("image/png")))) as image:
        assert image.format == "PNG" and image.size == (1500, 1200)
        assert image.getpixel((0, 0))[3] == 0
    assert window.figure.axes[0].get_ylabel() == "Latest label"
    assert set(tmp_path.iterdir()) == before


def test_invalid_plot_does_not_replace_clipboard(editor, monkeypatch):
    window, _ = editor
    captured = []
    monkeypatch.setattr(Q.QApplication, "clipboard", lambda: captured.append("called"))
    window.controls["xmin"].setText("nan")
    assert not window.copy_image()
    assert captured == []


def test_button_opens_independent_window_and_keeps_live_preview(monkeypatch):
    from pyomnix.data_process import easy_gui as gui
    app = Q.QApplication.instance() or Q.QApplication([])
    monkeypatch.setattr(gui, "PlotlyDashWidget", Q.QWidget)
    monkeypatch.setattr(gui.DataManipulator, "create_dash", lambda *a, **k: None)
    monkeypatch.setattr(gui.EasyDataWindow, "_schedule_dash_load", lambda *a: None)
    main = gui.EasyDataWindow()
    try:
        frame = pd.DataFrame({"x": [0, 1], "y": [2, 3]})
        node = main.project.add_file("sample", frame)
        item = Q.QTreeWidgetItem(["sample"])
        node.tree_item = item
        main.tree.addTopLevelItem(item)
        item.setSelected(True)
        assert len(main.fig.data) == 1
        main.btn_plot.click()
        children = main.findChildren(StaticPlotWindow)
        assert len(children) == 1 and children[0].isVisible()
        child = children[0]
        main.project.update_data("sample", frame * 10)
        main.plot_data()
        np.testing.assert_array_equal(child.figure.axes[0].lines[0].get_ydata(), [2, 3])
        np.testing.assert_array_equal(main.fig.data[0].y, [20, 30])
        child.close()
    finally:
        main.close()
        main.deleteLater()
        app.processEvents()
