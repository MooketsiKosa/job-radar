"""Run the full pipeline: fetch -> filter -> score -> digest -> notify."""
import argparse
import datetime
import json
import os
import sys

from .fetch import fetch_jobs
from .filter import filter_jobs, load_seen, save_seen
from .score import score_jobs
from .local_score import score_jobs_local
from .gemini import ask_gemini
from .score import ask_claude
from .digest import top_jobs, format_text, format_html
from .notify import send_telegram, send_email


def load_cv():
    cv = os.environ.get("CV_TEXT")
    if cv:
        return cv
    if os.path.exists("cv.txt"):
        with open("cv.txt", encoding="utf-8") as f:
            return f.read()
    sys.exit("No CV found. Create cv.txt or set CV_TEXT.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="print the digest, do not send or save state")
    ap.add_argument("--config", default="config.json")
    args = ap.parse_args()

    with open(args.config, encoding="utf-8") as f:
        cfg = json.load(f)
    cv = load_cv()
    seen = load_seen("seen.json")

    fetched = fetch_jobs(cfg)
    candidates = filter_jobs(fetched, cfg, seen)
    print(f"Fetched {len(fetched)}, {len(candidates)} new candidates after filtering.")
    scorer = cfg.get("scorer", "local")
    print(f"Scoring with: {scorer}")
    if scorer == "local":
        scored = score_jobs_local(candidates, cv, cfg)
    elif scorer == "gemini":
        scored = score_jobs(candidates, cv, cfg, ask=ask_gemini, model_key="gemini_model")
    elif scorer == "claude":
        scored = score_jobs(candidates, cv, cfg, ask=ask_claude)
    else:
        sys.exit("config.json 'scorer' must be local, gemini or claude.")
    best = top_jobs(scored, cfg)

    date = datetime.date.today().isoformat()
    text, body = format_text(best, date), format_html(best, date)
    print(text)
    if args.dry_run:
        return

    sent = send_telegram(text)
    sent = send_email(f"Job Radar {date}", text, body) or sent
    if not sent:
        sys.exit("Nothing sent: configure Telegram or email. State not saved.")
    # Only mark jobs as seen once the digest was delivered.
    save_seen("seen.json", seen | {j["id"] for j in candidates})
    with open("stats.log", "a", encoding="utf-8") as f:
        f.write(f"{date},fetched={len(fetched)},candidates={len(candidates)},sent={len(best)}\n")


if __name__ == "__main__":
    main()
