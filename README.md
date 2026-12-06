# SortWise

Explainable waste sorting and collection planning for campuses and neighbourhoods. Arbiter Hacks V1, Theme Track: Rethinking Waste.

Most sorting apps give a label with no reason. SortWise gives the stream, a confidence, and the reason a human operator can audit. Contamination rules stop greasy or chemical items from spoiling a whole recycling load, which is the main reason loads get rejected and landfilled anyway.

## Run

```bash
python3 sortwise.py
python3 -m unittest discover -s tests
```

Python 3 standard library only, no install step.

## What it does

- Classifies items into recycle, compost, reuse, hazardous, or landfill with named reasons.
- Contamination guard: greasy cardboard goes to landfill with an explanation, chemical contamination overrides to hazardous, wet paper goes to compost.
- Unknown materials default safely to landfill and are flagged for human review instead of being guessed.
- Audit totals kilograms per stream and computes the diversion rate. On the bundled campus dataset: 20.0 kg total, 84.5 percent diverted from landfill, one item flagged for review.
- Collection planner forecasts days until each bin overflows and builds a nearest neighbour route for bins due within the horizon, skipping bins that can wait. Demo route collects canteen compost, library paper, and workshop hazardous in 3.03 km.

## Measure of success

Diversion rate by weight, contamination incidents per load, and overflow events per month. All three are computed from the same audit output, so a pilot can compare before and after with no extra instrumentation.

## Tests

11 unit tests cover contamination overrides, wet paper, unknown material review flagging, diversion math, overflow forecasting, and route ordering.

## AI disclosure

AI assisted with brainstorming, drafting, and code support. All code was reviewed and tested by the entrant. The product itself contains no AI model, it is transparent rules an operator can read.
