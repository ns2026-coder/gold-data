# gold-data

Norman's raw gold (XAUUSD) **1-minute** price history. The 5-minute, 15-minute, 1-hour and 4-hour candles live in `ns2026-coder/gold-data-2`, built from this data. Both repos are kept out of the Obsidian vault so the vault stays small and quick to sync. Research results, summaries and test write-ups stay in the vault (`ns2026-coder/obsidian-vault`).

## Layout
```
xauusd/m1/bid/YYYY/xauusd_bid_m1_YYYY_MM.csv
xauusd/m1/ask/YYYY/xauusd_ask_m1_YYYY_MM.csv
audits/                         one note per imported year (row counts, gaps, checks)
```

## File format (as imported so far)
- One file per month and side, with a header row `timestamp,open,high,low,close`.
- Columns: `timestamp_ms_utc, open, high, low, close`, 1-minute candles.
- A full 31-day month has 44,640 rows.

## Rules
- Imports are done **one year at a time**: all 12 months of bid and ask, one audit note, one commit per year. Keep the files monthly.
- Any AI may read everything here.
- Whoever runs an import owns those files and its audit note, and logs the import in its own Activity Log in the vault ([AI Rules](https://github.com/ns2026-coder/obsidian-vault/blob/main/AI%20Rules.md)).
- Keep every file under 100 MB (monthly files are about 2 MB).
- Never rewrite or delete history someone else imported. Raise it in the vault's `Decisions Needed.md` instead.

## Source and tools
- Source: the public dataset github.com/3650326613-png/dukascopy_xauusd_1m_data (Dukascopy prices downloaded with `dukascopy-node`, UTC), commit `1d8e4c0`. It covers January 2010 to 20 August 2026; the August 2026 file is partial.
- `tools/import_year.sh <source clone> <year>` copies one year into this layout.
- `tools/audit_year.py <year> "<source>"` checks it (sorted, unique and in-month timestamps; valid OHLC; bid/ask line up; ask not below bid; longest gaps) and writes `audits/<year>.md`. Tests: `cd tools && python3 -m unittest`.
