"""Free, offline scorer: compares skills named in the ad with skills named in the CV.
No API, no cost, and your CV never leaves your machine. Fully explainable."""
import re

# canonical skill -> regex alternatives (matched on word boundaries)
SKILLS = {
    "Java": [r"java"], "Spring Boot": [r"spring boot", r"spring"], "Hibernate": [r"hibernate", r"jpa"],
    "C#": [r"c#", r"c sharp"], ".NET": [r"\.net", r"dotnet", r"asp\.net"], "Entity Framework": [r"entity framework"],
    "Python": [r"python"], "JavaScript": [r"javascript"], "TypeScript": [r"typescript"],
    "React": [r"react"], "Angular": [r"angular"], "HTML/CSS": [r"html", r"css"],
    "SQL": [r"sql", r"mysql", r"postgres(?:ql)?", r"sql server"], "MongoDB": [r"mongodb"],
    "REST APIs": [r"rest(?:ful)?", r"web api", r"apis?"], "Git": [r"git", r"github"],
    "Docker": [r"docker"], "Kubernetes": [r"kubernetes", r"k8s"], "CI/CD": [r"ci/cd", r"jenkins", r"github actions"],
    "Azure": [r"azure"], "AWS": [r"aws"], "GCP": [r"gcp", r"google cloud"],
    "Linux": [r"linux"], "Agile": [r"agile", r"scrum"], "Testing": [r"unit test(?:ing)?", r"junit", r"nunit", r"xunit", r"pytest"],
    "Machine learning": [r"machine learning", r"\bml\b"], "Deep learning": [r"deep learning", r"neural networks?"],
    "LLMs": [r"llms?", r"large language models?", r"generative ai", r"prompt engineering"],
    "TensorFlow": [r"tensorflow"], "PyTorch": [r"pytorch"], "scikit-learn": [r"scikit-learn", r"sklearn"],
    "Pandas/NumPy": [r"pandas", r"numpy"], "Data structures": [r"data structures", r"algorithms"],
    "OOP": [r"oop", r"object[- ]oriented"], "Microservices": [r"microservices?"],
}
TRACK_CORE = {"java": ["Java"], "csharp": ["C#", ".NET"], "ai": ["Machine learning", "LLMs", "Python"]}


def _has(text, patterns):
    return any(re.search(r"(?<![a-z0-9])" + p + r"(?![a-z0-9])", text) for p in patterns)


def extract_skills(text):
    text = text.lower()
    return {name for name, pats in SKILLS.items() if _has(text, pats)}


def score_job(job, cv_skills):
    text = f"{job['title']} {job['description']}"
    ad = extract_skills(text)
    title_skills = extract_skills(job["title"])
    track = job.get("track", "other")
    core = set(TRACK_CORE.get(track, []))
    if not ad:
        return {"score": 20, "track": track, "missing_skills": [],
                "reason": "No recognisable skills in the ad, so fit can't be judged."}
    # weight core and title skills double
    weight = lambda s: 2 if (s in core or s in title_skills) else 1
    total = sum(weight(s) for s in ad)
    have = sum(weight(s) for s in ad if s in cv_skills)
    score = round(100 * have / total)
    if core and not (core & cv_skills):
        score = min(score, 35)  # you don't list the role's core skill
    missing = sorted((s for s in ad if s not in cv_skills), key=lambda s: -weight(s))[:5]
    matched = sorted(s for s in ad if s in cv_skills)
    reason = (f"CV matches {len(matched)} of {len(ad)} skills named in the ad"
              + (f" ({', '.join(matched[:4])})." if matched else "."))
    return {"score": score, "track": track, "missing_skills": missing, "reason": reason}


def score_jobs_local(jobs, cv, cfg):
    cv_skills = extract_skills(cv)
    return [{**j, **score_job(j, cv_skills)} for j in jobs[: cfg["max_jobs_to_score"]]]
