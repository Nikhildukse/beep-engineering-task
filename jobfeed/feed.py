"""Utilities for cleaning and searching the fresher job feed."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Iterable

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}
DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "jobs.json"


def load(path: str | Path | None = None) -> list[dict[str, Any]]:
    """Load jobs from *path*, defaulting to this repository's data/jobs.json."""
    source = Path(path) if path is not None else DATA_FILE
    with source.open(encoding="utf-8") as file:
        return json.load(file)


def normalize_city(city: str) -> str:
    """Return a consistently formatted city name, applying known aliases."""
    cleaned = " ".join(str(city).strip().split())
    if not cleaned:
        return ""
    return CITY_ALIASES.get(cleaned.casefold(), cleaned.title())


def min_years(experience: str) -> int | None:
    """Return the lowest stated experience value; fresher/intern roles are 0."""
    text = str(experience or "").casefold()
    if "fresher" in text or "intern" in text:
        return 0
    numbers = re.findall(r"\d+", text)
    return min(map(int, numbers)) if numbers else None


def is_fresher(job: dict[str, Any]) -> bool:
    """A post is for freshers if it accepts zero or one years of experience."""
    years = min_years(job.get("experience", ""))
    return years is not None and years <= 1


def dedupe(jobs: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Remove duplicate posts using case-insensitive company/title/city identity."""
    seen: set[tuple[str, str, str]] = set()
    output: list[dict[str, Any]] = []
    for job in jobs:
        key = tuple(" ".join(str(job.get(field, "")).split()).casefold()
                    for field in ("company", "title", "city"))
        # URL is intentionally excluded: tracking parameters must not create a new post.
        if key not in seen:
            seen.add(key)
            output.append(job)
    return output


def _newest_first(jobs: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Sort ISO/date-like posted_on values newest first; missing dates go last."""
    return sorted(jobs, key=lambda job: str(job.get("posted_on") or ""), reverse=True)


def fresher_feed(jobs: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return deduplicated fresher jobs with normalized city names."""
    cleaned = [dict(job, city=normalize_city(job.get("city", "")))
               for job in dedupe(jobs) if is_fresher(job)]
    return _newest_first(cleaned)


def search(
    jobs: Iterable[dict[str, Any]],
    city: str | None = None,
    role_contains: str | None = None,
    fresher_only: bool = True,
) -> list[dict[str, Any]]:
    """Filter jobs by city and role, optionally limiting results to freshers.

    City matching is alias-aware and case-insensitive. Role matching checks whether
    ``role_contains`` occurs in the job title, also case-insensitively.
    Results are deduplicated, city-normalized, and sorted newest first.
    """
    normalized_city = normalize_city(city) if city else None
    role_query = str(role_contains or "").strip().casefold()
    filtered: list[dict[str, Any]] = []

    for job in dedupe(jobs):
        job_city = normalize_city(job.get("city", ""))
        if normalized_city and job_city.casefold() != normalized_city.casefold():
            continue
        if role_query and role_query not in str(job.get("title", "")).casefold():
            continue
        if fresher_only and not is_fresher(job):
            continue
        filtered.append(dict(job, city=job_city))

    return _newest_first(filtered)
