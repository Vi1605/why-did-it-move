import numpy as np
import pandas as pd

from src.generate_data import make_month
from src.two_way import drill_down


def test_breakdown_adds_up_to_the_top_driver():
    rng = np.random.default_rng(1)
    df = pd.concat([
        make_month(rng, pd.Timestamp("2025-05-01"), 8000),
        make_month(rng, pd.Timestamp("2025-06-01"), 8000),
    ])
    top, res = drill_down(df, "2025-05-01", "2025-06-01")
    assert top["segment"] == "PCW"
    for total in res.groupby("dimension")["contribution"].sum():
        assert abs(total - top["contribution"]) < 1e-9
