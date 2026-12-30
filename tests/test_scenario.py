import numpy as np
import pandas as pd

from src.generate_data import Scenario, make_month
from src.rca import run_rca


def test_can_plant_a_different_incident():
    scenario = Scenario(column="region", segment="London", pcw_grows=False)
    rng = np.random.default_rng(1)
    df = pd.concat([
        make_month(rng, pd.Timestamp("2025-05-01"), 8000, scenario),
        make_month(rng, pd.Timestamp("2025-06-01"), 8000, scenario),
    ])
    top = run_rca(df, "2025-05-01", "2025-06-01").iloc[0]
    assert top["segment"] == "London"
