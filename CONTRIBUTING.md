# Contributing to still-alive

Thanks for helping! This is a small, zero-dependency tool — please keep it that way.

## Ground rules

- **Standard library only.** No new dependencies, Python 3.10+.
- **Deterministic and explainable.** Every score point must come from a named
  signal, and the reason list must say so in both Chinese and English.
- **CLI and web stay in sync.** If you change scoring in `still_alive/core.py`,
  mirror it in `docs/index.html` in the same PR.
- **No fake data.** Demo data must stay clearly labeled as demo.

## Development

    git clone https://github.com/zaoqibushuijiao-ctrl/still-alive
    cd still-alive
    python3 -m unittest discover -s tests -v
    python3 -m still_alive --demo --lang zh

Time-dependent logic takes an injectable `now` — please write tests the same
way (fixed `now`, no sleeping, no network; mock `_api_get` for fetch tests).

## Ideas welcome

- New signals (contributor count, issue response time, release cadence)
- Better scoring tiers, with before/after examples of real repos
- Translations beyond Chinese/English
- Batch mode for checking a saved list of repos

Open an issue first for scoring changes so we can discuss the trade-offs.
