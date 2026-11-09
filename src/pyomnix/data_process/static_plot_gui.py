"""Static XY figure editor. Inputs are snapshots; export only creates new files."""
from __future__ import annotations

from io import BytesIO
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.backends.backend_qt import NavigationToolbar2QT
from matplotlib.colors import is_color_like
from matplotlib.markers import MarkerStyle
from matplotlib.ticker import AutoMinorLocator, MultipleLocator, ScalarFormatter
from PyQt6 import QtCore, QtGui, QtWidgets as Q

from .data_manipulator import DataManipulator
from .dialog_directories import dialog_path, remember_directory


class _ExportToolbar(NavigationToolbar2QT):
    toolitems = tuple(item for item in NavigationToolbar2QT.toolitems
                      if item[3] not in {"configure_subplots", "edit_parameters"})

    def __init__(self, canvas, editor):
        self._export_image = editor.export_image
        super().__init__(canvas, editor)

    def save_figure(self, *args):
        # Route toolbar saves through the same source-file protection as Export.
        self._export_image()


class StaticPlotWindow(Q.QMainWindow):
    """A non-modal, independent figure with explicit apply and export actions."""

    def __init__(self, datasets, x_column, y_column, source_paths, parent=None):
        super().__init__(parent, QtCore.Qt.WindowType.Window)
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setWindowTitle("PyOmnix — Static Plot")
        self.resize(1280, 850)
        self.datasets = []
        for name, frame in datasets:
            if not frame.columns.is_unique:
                raise ValueError(f"{name}: duplicate column names")
            if x_column not in frame or y_column not in frame:
                raise ValueError(f"{name}: missing X or Y column")
            self.datasets.append((name, frame[x_column].copy(deep=True),
                                   frame[y_column].copy(deep=True)))
        if not self.datasets:
            raise ValueError("Select at least one file to plot")
        self.x_column, self.y_column = x_column, y_column
        self.source_paths = source_paths
        self.figure = self.canvas = self.toolbar = None
        self._dirty = True
        self._syncing = False
        self.controls = {}
        self.defaults = {}

        central = Q.QWidget()
        self.setCentralWidget(central)
        layout = Q.QVBoxLayout(central)
        layout.addWidget(Q.QLabel(
            f"Snapshot: {len(self.datasets)} file(s)   |   X: {x_column}   |   Y: {y_column}"
        ))
        split = Q.QSplitter()
        layout.addWidget(split, 1)
        self.sections = Q.QToolBox()
        self.sections.setMinimumWidth(430)
        split.addWidget(self.sections)
        self.preview = Q.QWidget()
        self.preview_layout = Q.QVBoxLayout(self.preview)
        self.scroll = Q.QScrollArea()
        self.scroll.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.scroll.setWidgetResizable(False)
        self.preview_layout.addWidget(self.scroll, 1)
        split.addWidget(self.preview)
        split.setStretchFactor(1, 1)
        split.setSizes([450, 800])

        axes = self._section("Axes")
        self._text(axes, "xlabel", "X label", x_column)
        self._text(axes, "ylabel", "Y label", y_column)
        self._text(axes, "title", "Title", "")
        for axis in "xy":
            self._choice(axes, axis + "scale", axis.upper() + " scale", ["linear", "log"])
            for end in ["min", "max"]:
                self._text(axes, axis + end, axis.upper() + " " + end, "")
                self.controls[axis + end].setPlaceholderText("Auto")
            self._text(axes, axis + "step", axis.upper() + " major step", "")
            self.controls[axis + "step"].setPlaceholderText("Auto (linear axes only)")
        self._check(axes, "minor", "Minor ticks", False)
        self._choice(axes, "notation", "Linear tick labels", ["auto", "plain", "scientific"])

        curves = self._section("Curves and legend")
        self._choice(curves, "mode", "Plot type", ["line", "scatter", "line + markers"])
        self._number(curves, "linewidth", "Line width (pt)", 1, 0.1, 10)
        self._choice(curves, "linestyle", "Line style", ["-", "--", "-.", ":"])
        self._choice(curves, "marker", "Marker", ["o", "s", "^", "v", "D", "+", "x", "."])
        self._number(curves, "markersize", "Marker size (pt)", 3, 0.1, 30)
        note = Q.QLabel("Blank line, width, marker and size cells inherit defaults. "
                        "Double-click a color to choose. Line: -, --, -., :; marker: o, s, ^, None.")
        note.setWordWrap(True)
        curves.addRow(note)
        self.table = Q.QTableWidget(len(self.datasets), 7)
        self.table.setHorizontalHeaderLabels(["Show", "Legend", "Color", "Line", "Width", "Marker", "Size"])
        self.table.setMinimumHeight(210)
        self.table.setSelectionBehavior(Q.QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.horizontalHeader().setSectionResizeMode(Q.QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, Q.QHeaderView.ResizeMode.Stretch)
        self._reset_curves()
        self.table.itemChanged.connect(self._mark_dirty)
        self.table.cellDoubleClicked.connect(self._choose_color)
        curves.addRow(self.table)
        moves = Q.QHBoxLayout()
        for label, direction in [("Move up", -1), ("Move down", 1)]:
            button = Q.QPushButton(label)
            button.clicked.connect(lambda checked=False, d=direction: self._move_curve(d))
            moves.addWidget(button)
        curves.addRow(moves)
        self._check(curves, "legend", "Show legend", True)
        self._choice(curves, "legendloc", "Legend position",
                     ["best", "upper right", "upper left", "lower left", "lower right", "center"])
        self._number(curves, "legendfont", "Legend font (pt)", 8, 4, 40)
        self._check(curves, "legendframe", "Legend border", False)

        canvas_form = self._section("Canvas and appearance")
        self._number(canvas_form, "width", "Width (cm)", 12, 2, 60)
        self._number(canvas_form, "height", "Height (cm)", 9, 2, 60)
        self._text(canvas_form, "font", "Font family", "Times New Roman")
        self._number(canvas_form, "labelfont", "Axis label font (pt)", 10.5, 4, 48)
        self._number(canvas_form, "tickfont", "Tick font (pt)", 10.5, 4, 48)
        self._number(canvas_form, "spine", "Border width (pt)", 0.7, 0.1, 5)
        self._check(canvas_form, "grid", "Grid", False)
        for key, default in [("left", .19), ("bottom", .18), ("right", .97), ("top", .91)]:
            self._number(canvas_form, key, key.title() + " boundary (fraction)", default, 0, 1)

        export = self._section("Export")
        self._choice(export, "format", "Format", ["pdf", "png", "jpg"])
        self._choice(export, "dpi", "PNG / raster DPI", ["300", "600", "150", "1200"])
        self._check(export, "transparent", "Transparent background", False)
        self._check(export, "tight", "Crop whitespace (changes output size)", False)
        note = Q.QLabel("New files only. Existing files and input paths cannot be overwritten.")
        note.setWordWrap(True)
        export.addRow(note)

        actions = Q.QHBoxLayout()
        self.status = Q.QLabel("Unapplied changes")
        actions.addWidget(self.status, 1)
        for label, slot in [("Update preview", self.apply_preview),
                            ("Restore defaults", self.restore_defaults),
                            ("Export image", self.export_image)]:
            button = Q.QPushButton(label)
            button.clicked.connect(slot)
            actions.addWidget(button)
        layout.addLayout(actions)

    def _section(self, title):
        widget = Q.QWidget()
        form = Q.QFormLayout(widget)
        form.setFieldGrowthPolicy(Q.QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        scroll = Q.QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(widget)
        self.sections.addItem(scroll, title)
        return form

    def _register(self, form, key, label, widget, value, signal):
        self.controls[key] = widget
        self.defaults[key] = value
        form.addRow(label, widget)
        signal.connect(self._mark_dirty)

    def _text(self, form, key, label, value):
        widget = Q.QLineEdit(value)
        self._register(form, key, label, widget, value, widget.textChanged)

    def _number(self, form, key, label, value, low, high):
        widget = Q.QDoubleSpinBox()
        widget.setRange(low, high)
        widget.setDecimals(2)
        widget.setSingleStep(.1)
        widget.setValue(value)
        self._register(form, key, label, widget, value, widget.valueChanged)

    def _choice(self, form, key, label, values):
        widget = Q.QComboBox()
        widget.addItems(values)
        self._register(form, key, label, widget, values[0], widget.currentTextChanged)

    def _check(self, form, key, label, value):
        widget = Q.QCheckBox()
        widget.setChecked(value)
        self._register(form, key, label, widget, value, widget.toggled)

    def _value(self, key):
        widget = self.controls[key]
        if isinstance(widget, Q.QCheckBox):
            return widget.isChecked()
        if isinstance(widget, Q.QDoubleSpinBox):
            return widget.value()
        if isinstance(widget, Q.QComboBox):
            return widget.currentText()
        return widget.text().strip()

    def _mark_dirty(self, *args):
        if not self._syncing:
            self._dirty = True
            if hasattr(self, "status"):
                self.status.setText("Unapplied changes — update preview or export to apply")

    def _reset_curves(self):
        colors = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#000000"]
        for row, (name, _, _) in enumerate(self.datasets):
            for col, value in enumerate(["", name, colors[row % len(colors)], "", "", "", ""]):
                item = Q.QTableWidgetItem(value)
                if col == 0:
                    item.setFlags(QtCore.Qt.ItemFlag.ItemIsEnabled | QtCore.Qt.ItemFlag.ItemIsUserCheckable |
                                  QtCore.Qt.ItemFlag.ItemIsSelectable)
                    item.setCheckState(QtCore.Qt.CheckState.Checked)
                    item.setData(QtCore.Qt.ItemDataRole.UserRole, row)
                self.table.setItem(row, col, item)

    def _choose_color(self, row, col):
        if col == 2:
            color = Q.QColorDialog.getColor(QtGui.QColor(self.table.item(row, col).text()), self)
            if color.isValid():
                self.table.item(row, col).setText(color.name())

    def _move_curve(self, offset):
        row = self.table.currentRow()
        other = row + offset
        if row < 0 or not 0 <= other < self.table.rowCount():
            return
        for col in range(self.table.columnCount()):
            first, second = self.table.takeItem(row, col), self.table.takeItem(other, col)
            self.table.setItem(row, col, second)
            self.table.setItem(other, col, first)
        self.table.selectRow(other)
        self._mark_dirty()

    def restore_defaults(self):
        for key, value in self.defaults.items():
            widget = self.controls[key]
            if isinstance(widget, Q.QCheckBox):
                widget.setChecked(value)
            elif isinstance(widget, Q.QDoubleSpinBox):
                widget.setValue(value)
            elif isinstance(widget, Q.QComboBox):
                widget.setCurrentText(value)
            else:
                widget.setText(value)
        self._reset_curves()
        self._mark_dirty()

    def _build_figure(self):
        v = {key: self._value(key) for key in self.controls}
        if v["left"] >= v["right"] or v["bottom"] >= v["top"]:
            raise ValueError("Canvas boundaries must satisfy left < right and bottom < top")
        limits, steps = {}, {}
        for axis in "xy":
            limits[axis] = [float(v[axis + end]) if v[axis + end] else None for end in ["min", "max"]]
            lo, hi = limits[axis]
            for bound in [lo, hi]:
                if bound is not None and (not np.isfinite(bound) or (v[axis + "scale"] == "log" and bound <= 0)):
                    raise ValueError(f"{axis.upper()}: invalid axis limit")
            if lo is not None and hi is not None and lo >= hi:
                raise ValueError(f"{axis.upper()}: minimum must be less than maximum")
            steps[axis] = float(v[axis + "step"]) if v[axis + "step"] else None
            if steps[axis] is not None:
                if not np.isfinite(steps[axis]) or steps[axis] <= 0 or v[axis + "scale"] == "log":
                    raise ValueError(f"{axis.upper()}: major step requires a positive value on a linear axis")

        series = []
        for row in range(self.table.rowCount()):
            shown = self.table.item(row, 0)
            if shown.checkState() != QtCore.Qt.CheckState.Checked:
                continue
            index = shown.data(QtCore.Qt.ItemDataRole.UserRole)
            name, x, y = self.datasets[index]
            arrays = []
            for axis, values in [("x", x), ("y", y)]:
                try:
                    if np.iscomplexobj(values):
                        raise ValueError("Complex values are not supported")
                    data = pd.to_numeric(values, errors="raise").to_numpy(dtype=float)
                except (ValueError, TypeError) as exc:
                    raise ValueError(f"{name}: {axis.upper()} must contain real numbers") from exc
                invalid = ~np.isfinite(data)
                if v[axis + "scale"] == "log":
                    invalid |= data <= 0
                if invalid.any() or not len(data):
                    raise ValueError(f"{name}: {axis.upper()} contains {invalid.sum()} invalid values or is empty")
                arrays.append(data)
            label, color, style, width, marker, size = [self.table.item(row, c).text().strip() for c in range(1, 7)]
            style = style or v["linestyle"]
            marker = marker or v["marker"]
            width, size = float(width or v["linewidth"]), float(size or v["markersize"])
            if not is_color_like(color) or style not in ["-", "--", "-.", ":", "None"]:
                raise ValueError(f"{name}: invalid color or line style")
            MarkerStyle(marker)
            if not np.isfinite([width, size]).all() or width <= 0 or size <= 0:
                raise ValueError(f"{name}: width and marker size must be positive finite values")
            series.append((arrays, dict(label=label, color=color, linewidth=width,
                                       linestyle="None" if v["mode"] == "scatter" else style,
                                       marker="None" if v["mode"] == "line" else marker,
                                       markersize=size, markeredgecolor=color, markerfacecolor=color,
                                       alpha=1)))
        if not series:
            raise ValueError("At least one curve must be visible")

        # Explicit local settings avoid import-time rcParams changes or cached style imports.
        style = {"font.family": v["font"], "font.size": v["labelfont"],
                 "mathtext.fontset": "stix", "text.usetex": False,
                 "path.simplify": False,
                 "axes.labelsize": v["labelfont"], "xtick.labelsize": v["tickfont"],
                 "ytick.labelsize": v["tickfont"], "figure.facecolor": "white", "axes.facecolor": "white",
                 "text.color": "black", "axes.labelcolor": "black", "axes.edgecolor": "black",
                 "xtick.color": "black", "ytick.color": "black"}
        fig = None
        try:
            with mpl.rc_context(style), plt.ioff():
                fig, ax, params = DataManipulator.init_canvas(
                    1, 1, v["width"], v["height"],
                    sub_adj=(v["left"], v["bottom"], v["right"], v["top"], .2, .2),
                    lines_per_fig=len(series), dpi=100,
                )
                plt.close(fig)  # The Qt editor owns this figure, not pyplot's window manager.
                for i, (arrays, overrides) in enumerate(series):
                    params[0, 0, i].update(overrides)
                    ax.plot(*arrays, **params[0, 0, i])
                ax.set(xlabel=v["xlabel"], ylabel=v["ylabel"], title=v["title"],
                       xscale=v["xscale"], yscale=v["yscale"])
                DataManipulator.polish_axes(ax, spine_width=v["spine"], grid=v["grid"])
                for axis in "xy":
                    getattr(ax, "set_" + axis + "lim")(*limits[axis])
                    lo, hi = getattr(ax, "get_" + axis + "lim")()
                    if lo >= hi:
                        raise ValueError(f"{axis.upper()}: bounds exclude the automatic range")
                    obj = getattr(ax, axis + "axis")
                    if steps[axis] is not None:
                        if (hi - lo) / steps[axis] > 1000:
                            raise ValueError(f"{axis.upper()}: major step would create more than 1000 ticks")
                        obj.set_major_locator(MultipleLocator(steps[axis]))
                    if v[axis + "scale"] == "linear":
                        formatter = ScalarFormatter(useOffset=False)
                        if v["notation"] == "plain":
                            formatter.set_scientific(False)
                        elif v["notation"] == "scientific":
                            formatter.set_powerlimits((0, 0))
                        obj.set_major_formatter(formatter)
                        if v["minor"]:
                            obj.set_minor_locator(AutoMinorLocator())
                if not v["minor"]:
                    ax.minorticks_off()
                if v["legend"]:
                    ax.legend(loc=v["legendloc"], fontsize=v["legendfont"], frameon=v["legendframe"])
                return fig
        except Exception:
            if fig is not None:
                plt.close(fig)
            raise

    def apply_preview(self):
        """Render first, then replace the preview; an invalid edit preserves the last figure."""
        try:
            figure = self._build_figure()
            canvas = FigureCanvasQTAgg(figure)
            canvas.draw()
            canvas.setFixedSize(round(figure.bbox.width), round(figure.bbox.height))
        except (ValueError, TypeError, RuntimeError) as exc:
            Q.QMessageBox.warning(self, "Cannot plot", str(exc))
            return False
        if self.toolbar is not None:
            self.preview_layout.removeWidget(self.toolbar)
            self.toolbar.deleteLater()
        previous = self.scroll.takeWidget()
        if previous is not None:
            previous.deleteLater()
        if self.figure is not None:
            plt.close(self.figure)
        self.figure, self.canvas = figure, canvas
        canvas.setContextMenuPolicy(QtCore.Qt.ContextMenuPolicy.CustomContextMenu)
        canvas.customContextMenuRequested.connect(self._show_image_menu)
        self.scroll.setWidget(canvas)
        self.toolbar = _ExportToolbar(canvas, self)
        self.preview_layout.addWidget(self.toolbar)
        for event in ["xlim_changed", "ylim_changed"]:
            figure.axes[0].callbacks.connect(event, self._sync_limits)
        self._dirty = False
        self.status.setText("Preview up to date — snapshot data, original row order")
        return True

    def _sync_limits(self, ax):
        self._syncing = True
        try:
            for axis in "xy":
                for end, bound in zip(["min", "max"], getattr(ax, "get_" + axis + "lim")()):
                    self.controls[axis + end].setText(format(bound, ".17g"))
        finally:
            self._syncing = False

    def _image_bytes(self, fmt):
        """Render the complete figure at export resolution without creating a file."""
        # Qt canvas resize events quantize to screen pixels. Restore the requested
        # physical dimensions so repeated previews cannot change the exported size.
        self.figure.set_size_inches(self._value("width") / 2.54,
                                    self._value("height") / 2.54, forward=False)
        buffer = BytesIO()
        options = {}
        if fmt in {"jpg", "jpeg"}:
            # JPEG has no alpha channel; always composite onto white.
            options.update(facecolor="white", edgecolor="white")
        with mpl.rc_context({"savefig.bbox": None, "pdf.fonttype": 42, "svg.fonttype": "path"}):
            self.figure.savefig(
                buffer, format=fmt, dpi=int(self._value("dpi")),
                transparent=self._value("transparent") and fmt not in {"jpg", "jpeg"},
                bbox_inches="tight" if self._value("tight") else None, **options,
            )
        return buffer.getvalue()

    def _show_image_menu(self, position):
        menu = Q.QMenu(self)
        copy_action = menu.addAction("Copy image")
        if menu.exec(self.canvas.mapToGlobal(position)) is copy_action:
            self.copy_image()

    def copy_image(self):
        if self._dirty or self.figure is None:
            if not self.apply_preview():
                return False
        try:
            png = self._image_bytes("png")
            image = QtGui.QImage.fromData(png, "PNG")
            if image.isNull():
                raise RuntimeError("Could not render the clipboard image")
            mime = QtCore.QMimeData()
            mime.setImageData(image)
            mime.setData("image/png", png)
            Q.QApplication.clipboard().setMimeData(mime)
        except (ValueError, RuntimeError, OSError) as exc:
            Q.QMessageBox.critical(self, "Copy failed", str(exc))
            return False
        self.status.setText("Image copied as PNG — no file created")
        return True

    def save_to(self, path):
        """Render to memory, then exclusively create the requested image file."""
        if self._dirty or self.figure is None:
            if not self.apply_preview():
                return False
        target = Path(path).resolve()
        fmt = target.suffix.lower().lstrip(".")
        if fmt not in {"pdf", "svg", "png", "jpg", "jpeg"}:
            raise ValueError("Use a .jpg, .png or .pdf filename (.jpeg and .svg are also accepted)")
        if target in self.source_paths or ":" in target.name:
            raise ValueError("Input files cannot be used as export destinations")
        image_bytes = self._image_bytes(fmt)
        with target.open("xb") as output:
            output.write(image_bytes)
        remember_directory("image_export", target.parent)
        self.status.setText(f"Saved: {target.name}")
        return True

    def export_image(self):
        fmt = self._value("format")
        filters = {"jpg": "JPEG image (*.jpg *.jpeg)", "png": "PNG image (*.png)",
                   "pdf": "PDF document (*.pdf)"}
        path, selected_filter = Q.QFileDialog.getSaveFileName(
            self, "Export static figure", dialog_path("image_export", f"figure.{fmt}"),
            ";;".join(filters.values()), filters[fmt],
        )
        if not path:
            return
        selected_format = next((key for key, value in filters.items() if value == selected_filter), None)
        if selected_format:
            fmt = selected_format
        suffix = Path(path).suffix.lower()
        if not suffix:
            path += "." + fmt
        elif selected_format and suffix in {".pdf", ".png", ".jpg", ".jpeg", ".svg"}:
            if not (fmt == "jpg" and suffix == ".jpeg"):
                path = str(Path(path).with_suffix("." + fmt))
        try:
            self.save_to(path)
        except (OSError, ValueError, RuntimeError) as exc:
            Q.QMessageBox.critical(self, "Export failed", str(exc))

    def closeEvent(self, event):
        if self.figure is not None:
            plt.close(self.figure)
        super().closeEvent(event)
