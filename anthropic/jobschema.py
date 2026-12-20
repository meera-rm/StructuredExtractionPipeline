from pydantic import BaseModel, Field, ValidationError


class JobPosting(BaseModel):
    title: str = Field(description="The job title only, e.g. 'Senior Data Engineer'. Do not include the company name.") # type: ignore
    job_type: str = Field(description="Employment type and work arrangement, e.g. 'Full-time, Hybrid' or 'Contract, Remote'.")
    location: str | None
    job_description: str
    salary: int | None
    responsibilities: list[str]
    qualifications: list[str]
    company_name: str | None = Field(description="Hiring company name, separate from the title.")
    years_experience_min: int | None = Field(description="Minimum years required, as a plain integer. Handle both patterns: '7+ years' -> 7, and a range like '1-4 years' -> 1 (the lower bound, same as the number-range rule).")
    insurance: bool | None
    types_of_insurance: str | None
    required_skills: list[str] = Field(description=(
        "Concrete technologies only, as SHORT names (1-3 words), never full sentences. "
        "Pull the tool/technology name out of the sentence and discard the rest. "
        "Example: 'Experience designing event-driven architectures using Kafka' -> 'kafka'; "
        "'Experience building CI/CD pipelines' -> 'ci/cd'. "
        "Do NOT include responsibilities, soft skills, years of experience, or degrees."
    ))

if __name__ == "__main__":
	good = { # type: ignore
		"title": "Senior Data Engineer",
		"job_type": "Full-time",
		"location": "New York, NY",
		"job_description": "We are looking for a Senior Data Engineer to join our team.",
		"salary": 120000,
		"responsibilities": ["Design and implement data pipelines", "Collaborate with data scientists"],
		"qualifications": ["Bachelor's degree in Computer Science", "5+ years of experience in data engineering"],
		"company_name": "Acme",
		"years_experience_min": 5,
		"insurance": True,
		"types_of_insurance": "Health, Dental, Vision",
		"required_skills": ["Python", "Airflow"]
	}

	print(JobPosting.model_validate(good))

	bad = dict(good, years_experience_min="5+") # type: ignore
	try:
		JobPosting.model_validate(bad)
	except ValidationError as e:
		print(e.json(indent=2))
	
