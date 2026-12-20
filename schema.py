"""JobPosting schema used by the live API (api.py). Copied from anthropic/jobschema.py."""

from pydantic import BaseModel, Field, field_validator


class JobPosting(BaseModel):
    title: str = Field(description="The job title only, e.g. 'Senior Data Engineer'. Do not include the company name.") # type: ignore
    required_skills: list[str] = Field(description=(
        "Concrete technologies only, as SHORT names (1-3 words), never full sentences. "
        "Pull the tool/technology name out of the sentence and discard the rest. "
        "Example: 'Experience designing event-driven architectures using Kafka' -> 'kafka'; "
        "'Experience building CI/CD pipelines' -> 'ci/cd'. "
        "Look through the WHOLE posting, not just a qualifications section: "
        "technologies mentioned in the description or as 'a plus' count. "
        "Only list technologies that appear in THIS posting. "
        "Do NOT include responsibilities, soft skills, years of experience, or degrees. "
        "Do NOT include agency, regulator, or program names (e.g. DEA, SAMHSA, OASAS)."
        ))
    job_type: str = Field(description="Employment type and work arrangement, e.g. 'Full-time, Hybrid' or 'Contract, Remote'.")
    location: str | None
    job_description: str | None = Field(description=(
        "A 1-2 sentence summary of the role in your own words. "
        "Use null only if the posting has no information about the role."))
    salary: int | None
    responsibilities: list[str]
    qualifications: list[str] = Field(description=(
        "Full requirement sentences as written in the posting. "
        "Use [] if the posting has no requirements section."))
    remote: bool = Field(description=(
        "True ONLY if the job is fully remote. "
        "Hybrid (any required days in the office) or onsite = False."
        ))
    company: str | None = Field(description=(
        "Hiring company name, separate from the title. "
        "Use null if the company is not named, withheld, or confidential."))
    years_experience_min: int | None = Field(description=(
        "Minimum years of experience required, as a number. "
        "'7+ years' -> 7; '5-7 yrs' -> 5; 'No prior experience required' -> 0; "
        "'new grads welcome' -> 0. Use null only if experience is not mentioned at all."
    ))
    insurance: bool | None
    types_of_insurance:  list[str] | None
    


    @field_validator("*", mode="before")
    @classmethod
    def blank_to_none(cls, v):
        if isinstance(v, str) and v.strip().lower() in {
            "none", "null", "n/a", "", "withheld", "confidential", "not specified"}:
            return None
        return v

    
