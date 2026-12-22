"""Optional LLM scoring through Google's Gemini API free tier (check current limits).
Note: on Google's free tier, prompts may be used to improve their products, so your CV text is sent
to them. Use the local scorer if that bothers you."""
import os
import time
import requests

URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def ask_gemini(prompt, model, session=requests, pause=7):
    time.sleep(pause)  # stay under free-tier requests-per-minute limits
    resp = session.post(
        URL.format(model=model),
        headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"], "content-type": "application/json"},
        json={"contents": [{"parts": [{"text": prompt}]}]},
        timeout=60,
    )
    resp.raise_for_status()
    parts = resp.json()["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts)
