"""Core logic for still-alive: is this GitHub project still alive?

Standard library only. Scoring is deterministic and explainable:
every point comes from a named signal.

Weights (total 100):
- Last push freshness ...... 50  (the strongest sign of life)
- Latest release freshness . 20
- Open-issue backlog ....... 15  (fewer open issues = healthier)
- Popularity (stars/forks) . 15

Verdicts: alive / slowing / dormant / dead / archived.
An archived repo is always "archived". A repo with no push for over
two years is always "dead", however famous it once was.
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

API_BASE = "https://api.github.com"

VERDICT_LABELS = {
    "en": {
        "alive": "ALIVE",
        "slowing": "SLOWING DOWN",
        "dormant": "DORMANT",
        "dead": "DEAD",
        "archived": "ARCHIVED",
    },
    "zh": {
        "alive": "还活着",
        "slowing": "在放缓",
        "dormant": "休眠中",
        "dead": "已停更",
        "archived": "已归档",
    },
}

_REPO_RE = re.compile(r"^([A-Za-z0-9][A-Za-z0-9-]*)/([A-Za-z0-9._-]+)$")


def parse_repo_arg(text):
    """Parse 'owner/repo', a GitHub URL, or an SSH clone address.

    Returns (owner, repo). Raises ValueError on anything else.
    """
    if not text:
        raise ValueError("empty repo argument")
    s = text.strip()
    # SSH form: git@github.com:owner/repo.git
    m = re.match(r"^git@github\.com:([^/]+)/(.+?)(?:\.git)?$", s)
    if m:
        owner, repo = m.group(1), m.group(2)
    else:
        # URL form: https://github.com/owner/repo[/anything]
        m = re.match(r"^(?:https?://)?(?:www\.)?github\.com/([^/]+)/([^/?#]+)", s)
        if m:
            owner, repo = m.group(1), m.group(2)
        else:
            m = _REPO_RE.match(s)
            if not m:
                raise ValueError(f"cannot parse repo: {text!r} (expected owner/repo or a GitHub URL)")
            owner, repo = m.group(1), m.group(2)
    if repo.endswith(".git"):
        repo = repo[:-4]
    if not owner or not repo or repo in (".", ".."):
        raise ValueError(f"cannot parse repo: {text!r}")
    return owner, repo


def parse_time(value):
    """Parse an ISO-8601 timestamp from the GitHub API into an aware datetime."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    s = str(value).strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    dt = datetime.fromisoformat(s)
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _days_ago(dt, now):
    if dt is None:
        return None
    return max(0, (now - dt).days)


def _push_score(days):
    if days is None:
        return 0
    for limit, points in ((7, 50), (30, 45), (90, 38), (180, 30), (365, 20), (730, 10), (1095, 5)):
        if days <= limit:
            return points
    return 0


def _release_score(days):
    # No release at all is neutral-ish (8/20): plenty of healthy projects
    # ship from commits and never cut GitHub releases.
    if days is None:
        return 8
    for limit, points in ((30, 20), (90, 17), (180, 13), (365, 9), (730, 4)):
        if days <= limit:
            return points
    return 0


def _issue_score(open_issues):
    for limit, points in ((0, 15), (10, 13), (50, 11), (200, 8), (1000, 4)):
        if open_issues <= limit:
            return points
    return 2


def _popularity_score(stars, forks):
    score = 0
    for limit, points in ((10000, 10), (1000, 8), (100, 6), (10, 4), (1, 2)):
        if stars >= limit:
            score += points
            break
    for limit, points in ((1000, 5), (100, 4), (10, 3), (1, 1)):
        if forks >= limit:
            score += points
            break
    return score


def assess(data, now=None, lang="en"):
    """Score a repo from a normalized data dict.

    ``data`` keys: full_name, html_url, pushed_at, archived,
    open_issues, stars, forks, latest_release_at (may be None).
    ``now`` is injectable for tests. Returns a result dict with
    score (0-100), verdict, localized reasons, and raw signals.
    """
    if lang not in ("en", "zh"):
        lang = "en"
    now = parse_time(now) if now is not None else datetime.now(timezone.utc)

    pushed_at = parse_time(data.get("pushed_at"))
    release_at = parse_time(data.get("latest_release_at"))
    push_days = _days_ago(pushed_at, now)
    release_days = _days_ago(release_at, now)
    open_issues = int(data.get("open_issues") or 0)
    stars = int(data.get("stars") or 0)
    forks = int(data.get("forks") or 0)
    archived = bool(data.get("archived"))

    parts = {
        "push": _push_score(push_days),
        "release": _release_score(release_days),
        "issues": _issue_score(open_issues),
        "popularity": _popularity_score(stars, forks),
    }
    score = sum(parts.values())

    if archived:
        verdict = "archived"
        score = min(score, 10)
    elif push_days is None or push_days > 730:
        verdict = "dead"
    elif score >= 70 and push_days <= 180:
        verdict = "alive"
    elif score >= 45 and push_days <= 365:
        verdict = "slowing"
    elif score >= 25:
        verdict = "dormant"
    else:
        verdict = "dead"

    reasons = _reasons(lang, archived, push_days, release_days,
                       open_issues, stars, forks, parts)

    return {
        "repo": data.get("full_name") or "",
        "url": data.get("html_url") or "",
        "description": data.get("description") or "",
        "score": score,
        "verdict": verdict,
        "verdict_label": VERDICT_LABELS[lang][verdict],
        "lang": lang,
        "reasons": reasons,
        "score_parts": parts,
        "signals": {
            "pushed_at": pushed_at.isoformat() if pushed_at else None,
            "days_since_push": push_days,
            "latest_release_at": release_at.isoformat() if release_at else None,
            "days_since_release": release_days,
            "open_issues": open_issues,
            "stars": stars,
            "forks": forks,
            "archived": archived,
        },
    }


def _ago(days, lang):
    if lang == "zh":
        if days == 0:
            return "今天"
        if days < 30:
            return f"{days} 天前"
        if days < 365:
            return f"约 {days // 30} 个月前"
        return f"约 {days / 365:.1f} 年前"
    if days == 0:
        return "today"
    if days == 1:
        return "1 day ago"
    if days < 30:
        return f"{days} days ago"
    if days < 365:
        return f"about {days // 30} month(s) ago"
    return f"about {days / 365:.1f} year(s) ago"


def _reasons(lang, archived, push_days, release_days, open_issues, stars, forks, parts):
    zh = lang == "zh"
    reasons = []
    if archived:
        reasons.append("仓库已被作者归档（archived），不会再有更新。" if zh
                       else "The repository is archived by its owner; no further updates are expected.")
    if push_days is None:
        reasons.append("拿不到最近提交时间。" if zh else "No last-push time available.")
    else:
        reasons.append(
            f"最近一次提交在{_ago(push_days, lang)}（提交新鲜度 {parts['push']}/50 分）。" if zh
            else f"Last push was {_ago(push_days, lang)} (push freshness {parts['push']}/50)."
        )
    if release_days is None:
        reasons.append(
            f"没有 GitHub Release（发布新鲜度按中性计 {parts['release']}/20 分，很多健康项目只靠提交发布）。" if zh
            else f"No GitHub releases (release freshness scored neutrally, {parts['release']}/20; many healthy projects ship from commits)."
        )
    else:
        reasons.append(
            f"最新 Release 在{_ago(release_days, lang)}（发布新鲜度 {parts['release']}/20 分）。" if zh
            else f"Latest release was {_ago(release_days, lang)} (release freshness {parts['release']}/20)."
        )
    reasons.append(
        f"未关闭 Issue {open_issues} 个（积压情况 {parts['issues']}/15 分）。" if zh
        else f"{open_issues} open issue(s) (backlog {parts['issues']}/15)."
    )
    reasons.append(
        f"Stars {stars}、Forks {forks}（热度 {parts['popularity']}/15 分）。" if zh
        else f"{stars} star(s), {forks} fork(s) (popularity {parts['popularity']}/15)."
    )
    if not archived and push_days is not None and push_days > 730:
        reasons.append("超过两年没有提交，无论曾经多热门，都按已停更处理。" if zh
                       else "No push in over two years: counted as dead however popular it once was.")
    return reasons


def _api_get(path, token=None):
    req = urllib.request.Request(
        API_BASE + path,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "still-alive",
            **({"Authorization": f"Bearer {token}"} if token else {}),
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_repo(owner, repo, token=None):
    """Fetch and normalize repo data from the GitHub API.

    A repo with no releases makes /releases/latest return 404; that is
    tolerated and reported as latest_release_at=None. Other errors
    (404 for the repo itself, 403 rate limit, network) propagate.
    """
    info = _api_get(f"/repos/{owner}/{repo}", token)
    release_at = None
    try:
        release = _api_get(f"/repos/{owner}/{repo}/releases/latest", token)
        release_at = release.get("published_at") or release.get("created_at")
    except urllib.error.HTTPError as exc:
        if exc.code != 404:
            raise
    return {
        "full_name": info.get("full_name") or f"{owner}/{repo}",
        "html_url": info.get("html_url") or f"https://github.com/{owner}/{repo}",
        "description": info.get("description") or "",
        "pushed_at": info.get("pushed_at"),
        "archived": bool(info.get("archived")),
        "open_issues": info.get("open_issues_count") or 0,
        "stars": info.get("stargazers_count") or 0,
        "forks": info.get("forks_count") or 0,
        "latest_release_at": release_at,
    }


def demo_data(now=None):
    """Offline sample data (clearly fictional) for --demo and examples."""
    now = parse_time(now) if now is not None else datetime.now(timezone.utc)
    return {
        "full_name": "demo/example-project",
        "html_url": "https://github.com/demo/example-project",
        "description": "Offline demo data — not a real repository.",
        "pushed_at": (now - timedelta(days=3)).isoformat(),
        "archived": False,
        "open_issues": 8,
        "stars": 1234,
        "forks": 123,
        "latest_release_at": (now - timedelta(days=12)).isoformat(),
    }
