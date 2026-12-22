"""Fetch new job postings from the Adzuna API (free tier)."""
import os
import requests

API = "https://api.adzuna.com/v1/api/jobs/{country}/search/1"


def fetch_jobs(cfg, session=requests):
    app_id = os.environ.get("ADZUNA_APP_ID")
    app_key = os.environ.get("ADZUNA_APP_KEY")
    if not app_id or not app_key:
        raise RuntimeError("Set ADZUNA_APP_ID and ADZUNA_APP_KEY.")
    jobs = []
    for query in cfg["searches"]:
        resp = session.get(
            API.format(country=cfg["country"]),
            params={
                "app_id": app_id,
                "app_key": app_key,
                "what": query,
                "results_per_page": cfg["results_per_search"],
                "max_days_old": cfg["max_days_old"],
                "sort_by": "date",
                "content-type": "application/json",
            },
            timeout=30,
        )
        resp.raise_for_status()
        for r in resp.json().get("results", []):
            jobs.append(normalise(r))
    return jobs


def normalise(r):
    return {
        "id": str(r.get("id", "")),
        "title": (r.get("title") or "").strip(),
        "company": ((r.get("company") or {}).get("display_name") or "Unknown").strip(),
        "location": ((r.get("location") or {}).get("display_name") or "").strip(),
        "description": (r.get("description") or "").strip(),
        "url": r.get("redirect_url") or "",
    }
