# Why Did It Move?

KPI anomaly detection and automated root-cause analysis, built on synthetic UK motor-insurance renewal data.

## The problem

When a KPI such as the renewal rate suddenly moves, analysts spend hours slicing the data by channel, region and age to find out why. This project automates that.

## How it works

1. **Detect.** Each month's renewal rate is compared with the previous 6 months using a robust z-score (median and MAD), so past outliers don't distort the baseline.
2. **Explain.** The change in the overall rate is split by segment into a **rate effect** (customers in the segment behaved differently) and a **mix effect** (the segment's share of customers changed). Contributions add up exactly to the total change within each dimension.

## Key result

The data contains a planted incident: from June 2025, price-comparison-website (PCW) customers receive larger premium increases. The tool detected the June 2025 drop (robust z of about -25) and identified **channel = PCW** as the top driver of the -9.1 point move, with no hints given.The incident also increases PCW's share of customers, and the tool separates this mix effect from the rate effect.



![Renewal rate chart with anomalies, and PCW identified as the main driver](app.png)


## Run it yourself

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m src.generate_data
python -m src.load_db
pytest -q
https://kpi-why-did-it-move.streamlit.app
```

## Data note

The data is synthetic, generated with a hidden incident, because real insurer data is confidential.

## Evaluation

I tested the tool on 36 new synthetic scenarios: 24 with a planted price increase and 12 with no incident. Run it with `python -m src.evaluate`.

| Measure | Result |
|---|---|
| Incidents detected in their first month | 14 of 24 |
| Right cause ranked first (incident month given) | 23 of 24 |
| Scenarios with a false alarm | 1 of 36 |

Detection depends on size: 25% of small (+3 point), 50% of medium (+6) and 100% of large (+10) price increases were caught.

## Limitations and next steps

- Smaller incidents are often missed. A problem in one segment may move the overall rate by less than the 2 point minimum.
- The minimum move rule was chosen on the original dataset to remove its false alarms.
- Analysis is one dimension at a time. Contributions must not be added across dimensions.
- All data is synthetic, so results may not carry over to real insurer data.
- A two-way breakdown of the top driver runs from the terminal (`python -m src.two_way`) but is not in the app yet.
- Next: segment-level detection, to catch smaller incidents.
