"""Scored evaluation of the live API (api.py), using anthropic/jobschema.py's
actual JobPosting fields -- not the smaller schema nonapi/eval.py uses.

COMMENTED OUT: built during a later session detour beyond the original ask
(a React frontend wired to the Python extraction API). Not deleted -- the
logic is real and works (verified against the live API), just outside scope
of what was originally requested. Uncomment everything below to restore it.

Run (when restored): python anthropic/api_eval.py   (with uvicorn already running)
"""

# import sys
# from pathlib import Path
#
# import requests
#
# sys.path.insert(0, str(Path(__file__).parent))
# from jobschema import JobPosting  # noqa: E402
#
# API_URL = "http://localhost:8000/api/extract"
#
# schema = JobPosting.model_json_schema()
# LIST_FIELDS = ["responsibilities", "qualifications", "required_skills"]
# field_names = [name for name in schema["properties"].keys() if name not in LIST_FIELDS]
#
# EXAMPLES = [
#     (
#         """We're looking for a Software Engineer to build and maintain features across
#     our commerce platform, working within one of our core stacks
#     (.NET, Python/Django, or Go) depending on team assignment.
#     You'll implement well-tested code against established
#     architectural patterns, work closely with senior engineers
#     to grow your design judgment, and use AI-assisted development
#     tools as a standard part of how you work.
#
#     What We Need:
#     Bachelor's degree in Computer Science or related field.
#     1-4 years of professional software development experience.
#     Working proficiency in at least one of: C#/.NET, Python, or Go.
#     Demonstrated comfort using AI coding assistants.
#     Understanding of REST APIs and relational databases.
#     Familiarity with git-based version control.
#     Location: New York, NY, US. Company: Logicbroker.
#     """,
#         {
#             "title": "Software Engineer",
#             "job_type": None,
#             "location": "New York, NY",
#             "job_description": "We're looking for a Software Engineer to build and maintain features across our commerce platform, working within one of our core stacks (.NET, Python/Django, or Go) depending on team assignment. You'll implement well-tested code against established architectural patterns, work closely with senior engineers to grow your design judgment, and use AI-assisted development tools as a standard part of how you work.",
#             "salary": None,
#             "responsibilities": ["full development lifecycle", "Design, build, and test features within an assigned domain", "Diagnose and resolve bugs and production issues"],
#             "qualifications": ["1-4 years", "bachelors in computer science", "demonstrated comfort using AI coding assistants", "familiarity with git based version control", "understanding REST API and relational databases"],
#             "company_name": "Logicbroker",
#             "years_experience_min": 1,
#             "insurance": None,
#             "types_of_insurance": None,
#             "required_skills": ["C#/.NET", "Python", "Go"],
#         },
#     ),
#     (
#         """
#         Senior Data Engineer - Acme Corp
#         New York, NY (hybrid, 3 days onsite)
#
#         We're hiring a Senior Data Engineer with 7+ years building
#         production pipelines. You'll work in Python, Airflow, and AWS.
#         Base salary 145,000 - 175,000 depending on experience.
#         """,
#         {
#             "title": "Senior Data Engineer",
#             "job_type": None,
#             "location": "New York, NY",
#             "job_description": "We're hiring a Senior Data Engineer with 7+ years building production pipelines. You'll work in Python, Airflow, and AWS.",
#             "salary": 145000,
#             "responsibilities": ["building production pipelines"],
#             "qualifications": ["7+ years"],
#             "company_name": "Acme Corp",
#             "years_experience_min": 7,
#             "insurance": None,
#             "types_of_insurance": None,
#             "required_skills": ["Python", "Airflow", "AWS"],
#         },
#     ),
# ]
#
#
# def score_skills(actual: list, expected: list) -> tuple[float, set, set]:
#     actual_set = set(a.lower().strip() for a in actual)
#     expected_set = set(e.lower().strip() for e in expected)
#     if not expected_set:
#         return (1.0 if not actual_set else 0.0), set(), actual_set
#     matched = actual_set & expected_set
#     missing = expected_set - actual_set
#     extra = actual_set - expected_set
#     return len(matched) / len(expected_set), missing, extra
#
#
# def run_eval() -> None:
#     field_hits = {f: 0 for f in field_names}
#     field_total = {f: 0 for f in field_names}
#     list_field_scores = {f: [] for f in LIST_FIELDS}
#     failures = []
#
#     for i, (text, expected) in enumerate(EXAMPLES, start=1):
#         print(f"\n{'=' * 60}")
#         print("=" * 60)
#
#         r = requests.post(API_URL, json={"text": text})
#         if r.status_code != 200:
#             print(f"  API FAILED: status={r.status_code} body={r.text[:200]}")
#             failures.append(i)
#             continue
#
#         result = r.json()
#
#         for field in field_names:
#             field_total[field] += 1
#             actual_val = result.get(field)
#             expected_val = expected.get(field)
#             ok = actual_val == expected_val
#             field_hits[field] += int(ok)
#             mark = "OK" if ok else "MISS"
#             print(f"  [{mark:4}] {field:22} actual={actual_val!r:30} expected={expected_val!r}")
#
#         for field in LIST_FIELDS:
#             score, missing, extra = score_skills(
#                 result.get(field, []), expected.get(field, [])
#             )
#             list_field_scores[field].append(score)
#             mark = "OK" if score == 1.0 else "PART" if score > 0 else "MISS"
#             print(f"  [{mark:4}] {field:22} score={score:.2f}")
#             if missing:
#                 print(f"         missing: {sorted(missing)}")
#             if extra:
#                 print(f"         extra:   {sorted(extra)}")
#
#     print(f"\n{'=' * 60}")
#     print("SUMMARY")
#     print("=" * 60)
#     for field in field_names:
#         hits, total = field_hits[field], field_total[field]
#         pct = 100 * hits / total if total else 0
#         print(f"  {field:22} {hits}/{total}  ({pct:.0f}%)")
#
#     for field in LIST_FIELDS:
#         scores = list_field_scores[field]
#         if scores:
#             avg = sum(scores) / len(scores)
#             print(f"  {field + ' (avg)':22} {avg:.2f}")
#
#     if failures:
#         print(f"\n  API returned non-200 on examples: {failures}")
#
#
# if __name__ == "__main__":
#     run_eval()
