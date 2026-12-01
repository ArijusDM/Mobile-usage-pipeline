# Mobile-usage-pipeline
A Python and SQLite project for tuning synthetic mobile network sessions into daily data usage reports by city, with checks for duplicates, invalid records, and late arrivals.

## Run locally

From the project folder on Windows, run:

```powershell
py pipeline.py
```

The included sample has 4 sessions totaling 480 MB. For December 1, 2026,
the daily report gives Kaunas 80 MB and Vilnius 400 MB.

## Run the test

```powershell
py -m unittest discover -s tests -v
```

The test checks that a late session updates the correct city's total and
that replaying the same file leaves both city totals unchanged.