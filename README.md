# Job Radar

Every morning this finds new junior Java, junior C#/.NET and AI/ML job postings in South Africa,
asks Claude how well each fits your CV, and sends you the top 10.

**Pipeline:** `fetch.py` (Adzuna API) -> `filter.py` (rules: duplicates, seen, seniority, years) ->
`local_score.py` (default, free: compares skills in the ad with skills in your CV, nothing leaves your machine) or optionally `score.py`/`gemini.py` (LLM scoring, JSON validated, one retry) ->
`digest.py` (rank) -> `notify.py` (Telegram and/or email). `seen.json` stops repeats.

## Run locally
1. `python -m venv .venv`, activate it, then `pip install -r requirements.txt`
2. Put your CV as plain text in `cv.txt` (no ID number or address).
3. Copy `.env.example` to `.env`, fill in the keys, and load them (e.g. `set -a; source .env; set +a`).
4. `python -m pytest -q` then `python -m jobradar.main --dry-run`

## Limits to be honest about
- Fit scores are an AI opinion on the ad text; always read the ad.
- Adzuna doesn't list every job; matching is keyword-based, so some are missed.
- Years-of-experience filtering is a text pattern and can be wrong.

## Choosing the scorer (config.json -> "scorer")
- `local` (default): free, offline, explainable. Only knows the skills listed in `local_score.py`; add more to `SKILLS`.
- `gemini`: free-tier Gemini API, set `GEMINI_API_KEY`. Check Google's current free limits and model names, and note free-tier prompts may be used by Google to improve products, so your CV text is shared.
- `claude`: paid Anthropic API, set `ANTHROPIC_API_KEY`.
