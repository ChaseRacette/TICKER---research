# Decision-input snapshots

Save a separate dated JSON file here whenever Racette Investments relies on a live-data committee decision.

Each snapshot must preserve:

- the Yahoo Finance retrieval time and completed monthly window;
- raw month-end prices for every core ticker;
- whether the series used adjusted closes or an unadjusted-close fallback;
- calculated return, volatility, and correlation inputs;
- policy inputs; and
- the equal-weight, benchmark, and constrained-portfolio results.

Create one from the app's **Download reproducible decision inputs (.json)** button or run:

```powershell
python "Project 2\input_snapshot.py" --output "Capstone\snapshots\racette-input-snapshot-YYYY-MM-DD.json"
```

Never silently replace an existing snapshot. A later live run is a new observation, not a revision of the original decision.
