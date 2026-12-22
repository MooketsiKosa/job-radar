"""Rank scored jobs and format the daily message."""
import html


def top_jobs(scored, cfg):
    keep = [j for j in scored if j["score"] >= cfg["min_score"]]
    return sorted(keep, key=lambda j: j["score"], reverse=True)[: cfg["top_n"]]


def format_text(jobs, date):
    if not jobs:
        return f"Job Radar {date}: no strong matches today."
    lines = [f"Job Radar {date}: top {len(jobs)} matches", ""]
    for i, j in enumerate(jobs, 1):
        missing = ", ".join(j["missing_skills"]) or "none flagged"
        lines += [f"{i}. [{j['score']}] {j['title']} at {j['company']} ({j['location']})",
                  f"   Track: {j['track']} | Missing: {missing}",
                  f"   {j['reason']}",
                  f"   {j['url']}", ""]
    return "\n".join(lines)


def format_html(jobs, date):
    if not jobs:
        return f"<p>Job Radar {date}: no strong matches today.</p>"
    rows = []
    for j in jobs:
        e = html.escape
        rows.append(
            f"<p><b>[{j['score']}] {e(j['title'])}</b> at {e(j['company'])} ({e(j['location'])})<br>"
            f"Track: {e(j['track'])} | Missing: {e(', '.join(j['missing_skills']) or 'none flagged')}<br>"
            f"{e(j['reason'])}<br><a href=\"{e(j['url'])}\">Open job</a></p>")
    return f"<h3>Job Radar {date}</h3>" + "".join(rows)
