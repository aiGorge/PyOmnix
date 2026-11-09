import numpy as np
import pandas as pd
import pytest

from pyomnix.data_process.column_calculator import calculate_column, prepare_plot_columns


@pytest.mark.parametrize("expression,expected", [
    ("A + B * 2", [8, 12]), ("(A-B)/2", [-.5, 0]),
    ("-A ** 2", [-4, -16]), ("A % 3", [2, 1]),
    ("np.log(A)", np.log([2, 4])), ("np.log10(A)", np.log10([2, 4])),
    ("np.sqrt(A)", np.sqrt([2, 4])), ("np.abs(-A)", [2, 4]),
    ("np.exp(A)", np.exp([2, 4])), ("10", [10, 10]),
    ('col("V (mV)") / A', [5, 5]),
])
def test_elementwise_expressions_preserve_input(expression, expected):
    frame = pd.DataFrame({"A": [2., 4.], "B": [3., 4.], "V (mV)": [10., 20.]}, index=[7, 7])
    before = frame.copy(deep=True)
    np.testing.assert_allclose(calculate_column(frame, expression), expected)
    pd.testing.assert_frame_equal(frame, before)


@pytest.mark.parametrize("expression", [
    'np.load("file")', '__import__("os")', "A.__class__", "A[0]", "[x for x in A]",
    'col(A)', 'np.log(A, out=A)', 'np.log(A, B)', '(lambda: 1)()', '"text"',
    'A / 0', 'np.log(-A)', 'np.sqrt(-A)', 'np.exp(A * 10000)', 'unknown + 1',
])
def test_rejects_unsafe_or_invalid_expressions(expression):
    with pytest.raises(ValueError):
        calculate_column(pd.DataFrame({"A": [1., 2.]}), expression)


def test_batch_failure_does_not_mutate_any_frame():
    first = pd.DataFrame({"A": [1., 2.]})
    second = pd.DataFrame({"A": [0., 2.]})
    with pytest.raises(ValueError, match="second"):
        prepare_plot_columns([("first", first), ("second", second)], "log_A", "np.log(A)")
    assert list(first.columns) == ["A"] and list(second.columns) == ["A"]


def test_new_columns_can_be_used_in_later_calculations_without_overwriting():
    original = pd.DataFrame({"A": [1., 2.]}, index=[4, 8])
    result = prepare_plot_columns([("file", original)], "twice", "A*2")["file"]
    result2 = prepare_plot_columns([("file", result)], "again", "twice+1")["file"]
    assert result2["again"].tolist() == [3, 5]
    assert result2.index.tolist() == [4, 8]
    assert list(original.columns) == ["A"]
    with pytest.raises(ValueError, match="already exists"):
        prepare_plot_columns([("file", original)], "A", "A*2")


@pytest.mark.parametrize("values", [[1, np.nan], [1, np.inf], ["text", "2"]])
def test_missing_and_nonnumeric_values_are_reported(values):
    with pytest.raises(ValueError):
        calculate_column(pd.DataFrame({"A": values}), "A+1")
