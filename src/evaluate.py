"""Measure the tool on scenarios that were not used to build it."""
from pathlib import Path

import pandas as pd

from src.anomaly import detect_anomalies
from src.generate_data import Scenario, generate
from src.rca import run_rca

TARGETS = [("channel", "PCW"), ("channel", "Direct"), ("channel", "Broker"),
           ("region", "London"), ("region", "Scotland"), ("age_band", "18-24"),
           ("age_band", "35-49"), ("product", "Third Party")]
BUMPS = [3, 6, 10]  # extra premium increase, in % points
STARTS = ["2025-03-01", "2025-06-01", "2025-09-01"]


def scenarios():
    i = 0
    for column, segment in TARGETS:
        for bump in BUMPS:
            yield Scenario(STARTS[i % 3], column, segment, bump, pcw_grows=False)
            i += 1
    for _ in range(12):  # quiet scenarios: nothing happens
        yield Scenario(start=None, pcw_grows=False)


def evaluate(s, seed):
    df = generate(s, seed)
    monthly = (df.groupby("renewal_month")["renewed"].mean()
                 .rename("renewal_rate").reset_index())
    flags = detect_anomalies(monthly)
    flagged = flags.loc[flags["is_anomaly"], "renewal_month"]
    if s.start is None:
        return {"incident": False, "false_alarm": len(flagged) > 0}

    start = pd.Timestamp(s.start)
    top = run_rca(df, start - pd.DateOffset(months=1), start).iloc[0]
    return {
        "incident": True, "column": s.column, "segment": s.segment, "bump": s.bump,
        "detected": bool((flagged == start).any()),
        "false_alarm": bool((flagged < start).any()),
        "right_cause": bool(top["dimension"] == s.column and top["segment"] == s.segment),
    }


def main():
    res = pd.DataFrame([evaluate(s, 1000 + i) for i, s in enumerate(scenarios())])
    inc = res[res["incident"]].copy()
    for col in ["detected", "right_cause"]:
        inc[col] = inc[col].astype(bool)
    print(f"Incidents detected: {inc['detected'].sum()} of {len(inc)}")
    print(f"Right cause:        {inc['right_cause'].sum()} of {len(inc)}")
    print(f"Scenarios with a false alarm: {int(res['false_alarm'].sum())} of {len(res)}")
    print("\nBy size of price increase (share correct):")
    print(inc.groupby("bump")[["detected", "right_cause"]].mean().round(2))
    print("\nBy type of cause (share correct):")
    print(inc.groupby("column")[["detected", "right_cause"]].mean().round(2))
    Path("data").mkdir(exist_ok=True)
    res.to_csv("data/evaluation.csv", index=False)


if __name__ == "__main__":
    main()
