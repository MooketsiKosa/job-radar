"""Cheap rule-based filtering before any AI call (saves money and noise)."""
import json
import os
import re

YEARS = re.compile(r"(\d+)\s*\+?\s*(?:years|yrs)", re.I)


def load_seen(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return set(json.load(f))
    return set()


def save_seen(path, seen):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(sorted(seen), f, indent=1)


def find_track(job, tracks):
    text = f"{job['title']} {job['description']}".lower()
    for name, words in tracks.items():
        for w in words:
            pattern = r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])"
            if re.search(pattern, text):
                return name
    return None


def max_years_required(job):
    nums = [int(n) for n in YEARS.findall(job["description"])]
    return max(nums) if nums else 0


def filter_jobs(jobs, cfg, seen):
    out, keys = [], set()
    for job in jobs:
        if not job["id"] or job["id"] in seen:
            continue
        key = (job["title"].lower(), job["company"].lower())
        if key in keys:
            continue
        title = job["title"].lower()
        if any(w in title for w in cfg["exclude_title_words"]):
            continue
        if max_years_required(job) > cfg["max_years_experience"]:
            continue
        track = find_track(job, cfg["tracks"])
        if not track:
            continue
        keys.add(key)
        out.append({**job, "track": track})
    return out
