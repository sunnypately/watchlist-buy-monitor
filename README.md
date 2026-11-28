# Watchlist buy monitor

Live buy signals for a personal stock watchlist, plus similar names and recent Berkshire Hathaway buys.
Open the page on GitHub Pages; the Method tab explains the buy score.

- `index.html` — the page (live prices from Finnhub every 5 minutes)
- `data/watchlist.json` — price history and fundamentals, rebuilt each trading morning by `.github/workflows/refresh.yml`
- `tools/build_data.py` — rebuilds the data file; add or remove tickers in `SECTORS` there
- `tools/targets.json` — analyst price targets (update by hand)

Research tooling, not investment advice.
