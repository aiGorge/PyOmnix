import numpy as np
import pandas as pd
import pytest

from pyomnix.utils.data import scatter_to_candle


@pytest.mark.parametrize(
    ("mode", "interval", "groups"),
    [
        ("val", 1, [[0, .1, .2, .8], [1, 1.5], [3]]),
        ("count", 3, [[0, .1, .2], [.8, 1, 1.5], [3]]),
    ],
)
def test_candle_groups_on_irregular_samples(mode, interval, groups):
    x = np.array([.8, 3, .1, 0, 1.5, .2, 1])
    data = pd.DataFrame({"x": x, "y": np.sin(x)**2 + np.cos(x)})
    bars = scatter_to_candle(data, x_col="x", y_col="y", interval_mode=mode, interval=interval)
    expected = []
    for group in groups:
        values = data.set_index("x").loc[group, "y"]
        expected.append([values.iloc[0], values.max(), values.min(), values.iloc[-1]])
    np.testing.assert_allclose(bars[["start", "high", "low", "end"]], expected)
    if mode == "val":
        np.testing.assert_allclose(bars.x, [.5, 1.5, 3.5])
        np.testing.assert_allclose(bars.width, .8)


def test_single_sample_has_full_value_interval():
    data = pd.DataFrame({"x": [-.25], "y": [1]})
    bar = scatter_to_candle(data, x_col="x", y_col="y", interval=1).iloc[0]
    assert bar.x == -.5
    assert bar.width == .8


@pytest.mark.parametrize("interval", [0, 1.5])
def test_invalid_point_count_is_rejected(interval):
    data = pd.DataFrame({"x": [0], "y": [1]})
    with pytest.raises(ValueError, match="positive integer"):
        scatter_to_candle(data, x_col="x", y_col="y", interval_mode="count", interval=interval)
