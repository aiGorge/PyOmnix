"""Restricted, elementwise expressions for temporary plot columns; no file I/O."""
import ast

import numpy as np
import pandas as pd
from PyQt6 import QtWidgets as Q


FUNCTIONS = {name: getattr(np, name) for name in
             ("log", "log10", "log2", "exp", "sqrt", "abs", "sin", "cos", "tan")}
OPERATORS = {ast.Add: np.add, ast.Sub: np.subtract, ast.Mult: np.multiply,
             ast.Div: np.divide, ast.Pow: np.power, ast.Mod: np.remainder}


def calculate_column(frame: pd.DataFrame, expression: str) -> np.ndarray:
    """Evaluate whitelisted syntax without eval, attribute access, or arbitrary calls."""
    if not frame.columns.is_unique:
        raise ValueError("Duplicate column names are not supported")
    if not expression.strip() or len(expression) > 4096:
        raise ValueError("Enter an expression of 1–4096 characters")
    try:
        tree = ast.parse(expression.strip(), mode="eval")
    except SyntaxError as exc:
        raise ValueError(f"Invalid expression: {exc.msg}") from exc
    if sum(1 for _ in ast.walk(tree)) > 256:
        raise ValueError("Expression is too complex")
    columns = {}

    def column(name):
        if name not in frame.columns:
            raise ValueError(f"Column not found: {name}")
        if name not in columns:
            values = frame[name]
            if np.iscomplexobj(values):
                raise ValueError(f"Column {name!r} must contain real numbers")
            try:
                data = pd.to_numeric(values, errors="raise").to_numpy(dtype=float, copy=True)
            except (ValueError, TypeError) as exc:
                raise ValueError(f"Column {name!r} must contain real numbers") from exc
            if not np.isfinite(data).all():
                raise ValueError(f"Column {name!r} contains missing or infinite values")
            columns[name] = data
        return columns[name]

    def evaluate(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return np.float64(node.value)
        if isinstance(node, ast.Name):
            return column(node.id)
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](evaluate(node.left), evaluate(node.right))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = evaluate(node.operand)
            return value if isinstance(node.op, ast.UAdd) else np.negative(value)
        if isinstance(node, ast.Call) and not node.keywords and len(node.args) == 1:
            if isinstance(node.func, ast.Name) and node.func.id == "col":
                arg = node.args[0]
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    return column(arg.value)
                raise ValueError('Use col("column name") for columns with spaces or units')
            if (isinstance(node.func, ast.Attribute) and
                    isinstance(node.func.value, ast.Name) and node.func.value.id == "np" and
                    node.func.attr in FUNCTIONS):
                return FUNCTIONS[node.func.attr](evaluate(node.args[0]))
        raise ValueError('Only columns, numbers, + - * / ** %, and supported np functions are allowed')

    try:
        with np.errstate(divide="raise", invalid="raise", over="raise"):
            result = np.asarray(evaluate(tree.body), dtype=float)
    except (FloatingPointError, OverflowError) as exc:
        raise ValueError("Calculation failed: division by zero, invalid function domain, or overflow") from exc
    if result.ndim == 0:
        result = np.full(len(frame), result.item())
    if result.shape != (len(frame),) or not np.isfinite(result).all():
        raise ValueError("Result must contain one finite number per row")
    return result


def prepare_plot_columns(datasets, name: str, expression: str) -> dict[str, pd.DataFrame]:
    """Validate the entire selection before returning any new plot data."""
    name = name.strip()
    if not name:
        raise ValueError("Enter a name for the new plot column")
    prepared = {}
    for filename, frame in datasets:
        if name in frame.columns:
            raise ValueError(f"{filename}: column {name!r} already exists; choose a new name")
        try:
            values = calculate_column(frame, expression)
        except ValueError as exc:
            raise ValueError(f"{filename}: {exc}") from exc
        copied = frame.copy(deep=True)
        copied[name] = values
        prepared[filename] = copied
    if not prepared:
        raise ValueError("Select at least one data file")
    return prepared


class ColumnCalculatorDialog(Q.QDialog):
    def __init__(self, datasets, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Calculate plot column")
        self.resize(650, 530)
        self.datasets = datasets
        self.results = {}
        self.output_name = ""
        layout = Q.QVBoxLayout(self)
        note = Q.QLabel(
            f"Apply to {len(datasets)} selected file(s). Results exist only in plot memory; "
            "they are not included in data exports and are discarded when the project closes."
        )
        note.setWordWrap(True)
        layout.addWidget(note)
        form = Q.QFormLayout()
        layout.addLayout(form)
        self.name_edit = Q.QLineEdit()
        self.name_edit.setPlaceholderText("e.g. log_R")
        form.addRow("New plot column", self.name_edit)
        self.expression_edit = Q.QLineEdit()
        self.expression_edit.setPlaceholderText('e.g. np.log(col("R (ohm)")) or V / I')
        form.addRow("Expression", self.expression_edit)
        insert_row = Q.QHBoxLayout()
        self.column_combo = Q.QComboBox()
        common = [c for c in datasets[0][1].columns if all(c in df.columns for _, df in datasets)]
        self.column_combo.addItems([str(c) for c in common])
        insert_row.addWidget(self.column_combo, 1)
        insert_button = Q.QPushButton("Insert column")
        insert_button.clicked.connect(self._insert_column)
        insert_row.addWidget(insert_button)
        form.addRow("Common columns", insert_row)
        help_text = Q.QLabel(
            'Examples: np.log(R), (V1 - V2) / I, col("Voltage (V)") * 1000\n'
            'Operators: + - * / ** % and parentheses. Functions: '
            + ", ".join("np." + name for name in FUNCTIONS)
            + '. np.log is the natural logarithm. Use col("name") for spaces or units.'
        )
        help_text.setWordWrap(True)
        layout.addWidget(help_text)
        self.preview = Q.QTableWidget(0, 1)
        self.preview.setEditTriggers(Q.QAbstractItemView.EditTrigger.NoEditTriggers)
        self.preview.horizontalHeader().setSectionResizeMode(Q.QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.preview, 1)
        self.status = Q.QLabel("Preview shows the first 8 rows of the first selected file.")
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        buttons = Q.QHBoxLayout()
        for text, slot in [("Preview", self.preview_result), ("Apply to plots", self.accept),
                           ("Cancel", self.reject)]:
            button = Q.QPushButton(text)
            button.clicked.connect(slot)
            buttons.addWidget(button)
        layout.addLayout(buttons)
        self.name_edit.textChanged.connect(self._invalidate)
        self.expression_edit.textChanged.connect(self._invalidate)

    def _insert_column(self):
        if self.column_combo.currentText():
            self.expression_edit.insert(f"col({self.column_combo.currentText()!r})")
            self.expression_edit.setFocus()

    def _invalidate(self):
        self.results = {}
        self.preview.setRowCount(0)
        self.status.setText("Expression changed; preview or apply to calculate.")

    def preview_result(self):
        self.results = {}
        self.preview.setRowCount(0)
        try:
            self.output_name = self.name_edit.text().strip()
            results = prepare_plot_columns(self.datasets, self.output_name, self.expression_edit.text())
        except ValueError as exc:
            self.status.setText(str(exc))
            return False
        self.results = results
        filename, frame = next(iter(results.items()))
        self.preview.setHorizontalHeaderLabels([self.output_name])
        self.preview.setRowCount(min(8, len(frame)))
        for row, value in enumerate(frame[self.output_name].iloc[:8]):
            self.preview.setItem(row, 0, Q.QTableWidgetItem(format(value, ".12g")))
        self.status.setText(f"Validated {len(results)} file(s). Preview: {filename}, first 8 rows.")
        return True

    def accept(self):
        if self.preview_result():
            super().accept()
