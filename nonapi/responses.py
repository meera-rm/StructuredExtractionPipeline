# Canned model responses for the FakeClient tests.
# They match the full JobPosting in schema.py (13 fields).

FENCED = """```json
{
  "title": "Senior Data Engineer",
  "required_skills": ["Python", "Airflow", "AWS"],
  "job_type": "Full-time",
  "location": "New York, NY",
  "job_description": "Build and maintain production data pipelines.",
  "salary": null,
  "responsibilities": ["Build production pipelines"],
  "qualifications": ["7+ years building production pipelines"],
  "remote": true,
  "insurance": null,
  "types_of_insurance": null,
  "company": "Acme Corp",
  "years_experience_min": 7
}
```"""

WRONG_TYPES = """{
  "title": "Senior Data Engineer",
  "required_skills": "Python, Airflow, AWS",
  "job_type": "Full-time",
  "location": "New York, NY",
  "job_description": "Build and maintain production data pipelines.",
  "salary": null,
  "responsibilities": ["Build production pipelines"],
  "qualifications": ["7+ years building production pipelines"],
  "remote": true,
  "insurance": null,
  "types_of_insurance": null,
  "company": "Acme Corp",
  "years_experience_min": "7+"
}"""

VALID = """{
  "title": "Senior Data Engineer",
  "required_skills": ["Python", "Airflow", "AWS"],
  "job_type": "Full-time",
  "location": "New York, NY",
  "job_description": "Build and maintain production data pipelines.",
  "salary": null,
  "responsibilities": ["Build production pipelines"],
  "qualifications": ["7+ years building production pipelines"],
  "remote": true,
  "insurance": null,
  "types_of_insurance": null,
  "company": "Acme Corp",
  "years_experience_min": 7
}"""

ALWAYS_BAD = """{"title": "x", "company": null}"""

PROSE = "Sure! Here's the extracted data for that job posting:"
