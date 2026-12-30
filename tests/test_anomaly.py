import pandas as pd

from src.anomaly import detect_anomalies


def test_ignores_small_moves_but_flags_large_ones():
    monthly = pd.DataFrame({"renewal_rate": [0.72] * 6 + [0.732, 0.62]})
    flags = detect_anomalies(monthly)["is_anomaly"].tolist()
    assert flags[-2:] == [False, True]
