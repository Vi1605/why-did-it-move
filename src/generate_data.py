"""Generate synthetic UK motor-insurance renewal data with planted incidents.

Default story: from June 2025, Price Comparison Website (PCW) customers receive
much bigger premium increases, and the PCW share grows.
"""
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
CHANNELS = ["Direct", "PCW", "Broker", "Telephone"]
REGIONS = ["North", "Midlands", "South East", "South West", "London", "Scotland"]
AGE_BANDS = ["18-24", "25-34", "35-49", "50-64", "65+"]
PRODUCTS = ["Comprehensive", "Third Party"]

CHANNEL_EFFECT = {"Direct": 0.2, "PCW": -0.5, "Broker": 0.4, "Telephone": 0.0}
AGE_EFFECT = {"18-24": -0.3, "25-34": 0.0, "35-49": 0.0, "50-64": 0.0, "65+": 0.3}


@dataclass(frozen=True)
class Scenario:
    """What goes wrong, where and when. start=None means nothing happens."""
    start: str | None = "2025-06-01"
    column: str = "channel"   # channel, region, age_band or product
    segment: str = "PCW"
    bump: float = 10.0        # extra premium increase, in % points
    pcw_grows: bool = True    # does the PCW share also grow?


def make_month(rng, month, n, scenario=Scenario()):
    """Create n renewal offers for one month."""
    after = scenario.start is not None and month >= pd.Timestamp(scenario.start)
    shift = after and scenario.pcw_grows
    p_channel = [0.25, 0.40, 0.20, 0.15] if shift else [0.30, 0.30, 0.25, 0.15]

    data = {
        "channel": rng.choice(CHANNELS, n, p=p_channel),
        "region": rng.choice(REGIONS, n),
        "age_band": rng.choice(AGE_BANDS, n, p=[0.10, 0.25, 0.30, 0.25, 0.10]),
        "product": rng.choice(PRODUCTS, n, p=[0.7, 0.3]),
    }

    premium_change = rng.normal(5, 6, n)  # % price increase at renewal
    if after:  # THE INCIDENT
        hit = data[scenario.column] == scenario.segment
        premium_change = np.where(hit, premium_change + scenario.bump, premium_change)

    logit = (
        1.5
        - 0.09 * premium_change
        + pd.Series(data["channel"]).map(CHANNEL_EFFECT).to_numpy()
        + pd.Series(data["age_band"]).map(AGE_EFFECT).to_numpy()
    )
    p_renew = 1 / (1 + np.exp(-logit))
    renewed = (rng.random(n) < p_renew).astype(int)

    return pd.DataFrame({
        "renewal_month": month,
        **data,
        "premium_change_pct": premium_change.round(2),
        "renewed": renewed,
    })


def generate(scenario=Scenario(), seed=SEED):
    """Create 24 months of data for one scenario."""
    rng = np.random.default_rng(seed)
    months = pd.date_range("2024-01-01", "2025-12-01", freq="MS")
    frames = [make_month(rng, m, int(rng.normal(8000, 300)), scenario) for m in months]
    df = pd.concat(frames, ignore_index=True)
    df.insert(0, "policy_id", np.arange(1, len(df) + 1))
    return df


def main():
    df = generate()
    Path("data").mkdir(exist_ok=True)
    df.to_csv("data/renewals.csv", index=False)
    print(f"Saved {len(df):,} rows to data/renewals.csv")


if __name__ == "__main__":
    main()
    