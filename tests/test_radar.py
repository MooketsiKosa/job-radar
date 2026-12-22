import json
from jobradar.filter import filter_jobs, find_track, max_years_required
from jobradar.score import parse_result, score_jobs
from jobradar.digest import top_jobs, format_text
from jobradar.fetch import normalise

CFG = json.load(open("config.json"))


def job(id, title, desc="", company="Acme"):
    return {"id": id, "title": title, "company": company, "location": "Cape Town", "description": desc, "url": "u"}


def test_java_not_javascript():
    assert find_track(job("1", "Developer", "We use JavaScript"), CFG["tracks"]) is None
    assert find_track(job("1", "Junior Java Developer"), CFG["tracks"]) == "java"


def test_csharp_and_dotnet():
    assert find_track(job("1", "Junior C# Developer"), CFG["tracks"]) == "csharp"
    assert find_track(job("1", "Backend", "ASP.NET experience"), CFG["tracks"]) == "csharp"


def test_filters_seen_senior_years_duplicates():
    jobs = [job("1", "Junior Java Developer"), job("2", "Senior Java Developer"),
            job("3", "Java Developer", "5+ years experience"), job("4", "Junior Java Developer"),
            job("5", "Junior Java Developer", company="Other"), job("6", "Chef")]
    out = filter_jobs(jobs, CFG, seen={"5"})
    assert [j["id"] for j in out] == ["1"]


def test_years():
    assert max_years_required(job("1", "x", "min 2 years and 4+ years preferred")) == 4


def test_parse_result_valid_fenced_and_invalid():
    ok = '```json\n{"score": 82, "track": "java", "missing_skills": ["Docker"], "reason": "Good"}\n```'
    assert parse_result(ok)["score"] == 82
    assert parse_result("not json") is None
    assert parse_result('{"score": 400}') is None


def test_score_retries_then_skips():
    calls = []
    def flaky(prompt, model):
        calls.append(1)
        return "garbage" if len(calls) == 1 else '{"score": 70, "track": "java", "reason": "ok"}'
    scored = score_jobs([job("1", "Junior Java Developer")], "cv", CFG, ask=flaky)
    assert scored[0]["score"] == 70 and len(calls) == 2
    assert score_jobs([job("1", "x")], "cv", CFG, ask=lambda p, m: "bad") == []


def test_digest_sorted_and_thresholded():
    s = [{**job("1", "A"), "score": 50, "track": "java", "missing_skills": [], "reason": "r"},
         {**job("2", "B"), "score": 90, "track": "java", "missing_skills": [], "reason": "r"},
         {**job("3", "C"), "score": 10, "track": "java", "missing_skills": [], "reason": "r"}]
    best = top_jobs(s, CFG)
    assert [j["id"] for j in best] == ["2", "1"]
    assert "B at Acme" in format_text(best, "2026-12-22")


def test_normalise_handles_missing_fields():
    assert normalise({"id": 5})["company"] == "Unknown"


from jobradar.local_score import extract_skills, score_job, score_jobs_local

CV = "Third-year student. Java, Spring Boot, SQL, PostgreSQL, Git, HTML, CSS, JavaScript, OOP."


def test_extract_skills_word_boundaries():
    s = extract_skills("We need JavaScript and C# plus .NET")
    assert "JavaScript" in s and "C#" in s and ".NET" in s and "Java" not in s


def test_local_score_good_vs_poor_fit():
    cv = extract_skills(CV)
    good = score_job({**job("1", "Junior Java Developer", "Java, Spring Boot, SQL, Git"), "track": "java"}, cv)
    bad = score_job({**job("2", "Junior C# Developer", "C#, .NET, Azure, SQL"), "track": "csharp"}, cv)
    assert good["score"] == 100 and bad["score"] <= 35
    assert ".NET" in bad["missing_skills"]


def test_local_score_no_skills_in_ad():
    r = score_job({**job("3", "Developer", "Great team"), "track": "java"}, extract_skills(CV))
    assert r["score"] == 20


def test_score_jobs_local_shape():
    out = score_jobs_local([{**job("1", "Junior Java Developer", "Java"), "track": "java"}], CV, CFG)
    assert out[0]["reason"] and out[0]["score"] == 100
