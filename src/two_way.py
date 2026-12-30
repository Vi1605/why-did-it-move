"""Break the top driver down by each of the other columns."""
import pandas as pd

from src.generate_data import generate
from src.rca import DIMENSIONS, contribution_analysis, run_rca


def drill_down(df, base_month, cur_month):
    top = run_rca(df, base_month, cur_month).iloc[0]
    column, segment = top["dimension"], top["segment"]
    parts = []
    for other in DIMENSIONS:
        if other == column:
            continue
        pair = f"{column} x {other}"
        data = df.assign(**{pair: df[column] + " | " + df[other]})
        res = contribution_analysis(data, pair, base_month, cur_month)
        parts.append(res[res["segment"].str.startswith(segment + " | ")])
    return top, pd.concat(parts, ignore_index=True)


def main():
    top, res = drill_down(generate(), "2025-05-01", "2025-06-01")
    print(f"Top driver: {top['dimension']} = {top['segment']} "
          f"({top['contribution'] * 100:+.1f} pts)")
    for pair, group in res.groupby("dimension", sort=False):
        print(f"\n{pair}")
        for row in group.sort_values("contribution").itertuples():
            print(f"  {row.segment:<28} {row.contribution * 100:+.1f} pts"
                  f"   rate {row.r_0:.0%} -> {row.r_1:.0%}")


if __name__ == "__main__":
    main()
