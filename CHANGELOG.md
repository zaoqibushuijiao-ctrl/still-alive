# Changelog

## 0.1.0 — 2026-12-15

First release.

- CLI: `still-alive owner/repo` (full GitHub URLs and SSH addresses also accepted)
  with `--lang zh|en`, `--format text|markdown|json`, and an offline `--demo`.
- Scoring 0–100 from last-push freshness (50), latest-release freshness (20,
  no releases scored neutrally), open-issue backlog (15), and stars/forks (15).
- Verdicts: alive / slowing / dormant / dead / archived, with localized reasons.
  Archived repos are always `archived`; no push in over two years is always `dead`.
- `GITHUB_TOKEN` environment variable support for a higher API rate limit.
- Mobile-friendly Chinese web version in `docs/index.html` (pure JS, GitHub
  public API, same scoring as the CLI).
- Standard library only, Python 3.10+, zero dependencies.
