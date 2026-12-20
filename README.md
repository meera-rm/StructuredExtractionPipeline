# Structured Extraction Pipeline

A Python pipeline that turns messy, unstructured job postings into validated, type-safe objects using an LLM. It stays reliable even when the model returns malformed or wrong output.

- **Pydantic schema as the extraction contract.** Field-level descriptions double as prompt guidance sent to the model.
- **Bounded retry loop.** Validation errors are fed back to the LLM as repair instructions instead of being discarded. Every attempt is logged.
- **Schema-enforced structured output.** An optional mode passes the JSON schema to the model API, so the model can only return correctly shaped JSON.
- **Rules enforced in code, not just in the prompt.** Validators normalize null-like values, and a grounding check removes skills that never appear in the source text.
- **Swappable LLM client.** It runs locally via Ollama or hosted via the Anthropic API (`LLM_PROVIDER=anthropic`). An 8-test pytest suite uses a scripted fake client, so tests are deterministic and free.
- **Labeled evaluation harness.** It scores per-field accuracy plus skill recall and precision, and compares prompt-only against structured-output mode.

**Tech:** Python, Pydantic, pytest, FastAPI, React (Vite), Ollama (`llama3.2:3b`), Anthropic API (Claude, for the hosted version)

## What this project does

The pipeline takes free-text job postings and returns validated `JobPosting` objects. When the model's response fails validation, the validation error itself is sent back to the model as a follow-up instruction ("here's what's wrong, fix it"), instead of failing or blindly retrying. This repeats up to a fixed number of attempts before raising a documented failure.

The project separates checking that output is **valid** from checking that it is **correct**:

- **Schema validation (Pydantic) checks validity only.** `remote: true` for a hybrid job passes, because it is a valid boolean.
- **Unit tests check that the pipeline code works** (retries, fence stripping, the max-attempts limit), not that the model's answers are correct.
- **The labeled eval checks correctness.** It compares the model's answers to hand-labeled expected values, which is how wrong `company` and `remote` values and invented skills were found.
- **The grounding check is a partial correctness check that runs on every request.** It removes any skill that does not appear in the posting text. It cannot catch every wrong answer, but it prevents invented skills.

This is a personal learning project (see `Structured_Extraction_Pipeline_NOTES.md`) built to understand, from first principles, the pattern that libraries like Instructor or LangChain's output parsers implement for you.

## How the rules are enforced

`schema.py` defines what a `JobPosting` can and can't contain. Its rules come in two kinds: constraints that code enforces, and instructions that only guide the model. A third kind of rule lives outside the schema.

**1. Constraints are enforced by Pydantic on every response.**
- **Types:** `years_experience_min: int | None`. If the model returns `"7+"`, validation fails and the retry loop sends the error back.
- **Required vs. optional:** `title` must exist; `company` can be `null`.
- **Shapes:** `required_skills` must be a list, not a single string.
- **The `blank_to_none` validator** turns `"N/A"`, `"confidential"`, `"none"` and similar values into `null` before checking.

**2. Instructions are only guidance.** The `Field(description=...)` text is copied into the prompt by `build_prompt`. Examples:
- "`remote` is True ONLY if the job is fully remote; hybrid = False."
- "'new grads welcome' -> 0 years."
- "No agency or regulator names in skills."

Pydantic never checks these. If the model says `remote: true` for a hybrid job, that is still a valid boolean, so it passes. The labeled eval exists to catch instructions that the model ignores.

**3. Some rules need the source text, so they live in code.** "Every skill must appear in the posting" can't be a schema rule, because the schema never sees the original text. `drop_ungrounded_skills` in `extractor.py` enforces it after validation and logs what it removes.

| Rule type | Where it lives | Enforced? | What catches a violation |
|---|---|---|---|
| Shape and types | schema fields | Yes | Pydantic -> retry |
| Cleanup (N/A -> null) | schema validator | Yes | runs automatically |
| Meaning ("hybrid = not remote") | schema descriptions | No | labeled eval |
| Grounding (skill must be in the text) | `extractor.py` | Yes | dropped and logged |

**In short:** the schema guarantees the output is *well-formed*; the eval measures whether it is *correct*.

## How it works

```
text -> prompt(schema) -> LLM -> raw string
                                   |
                        strip fences + model_validate
                                   |
              +--------------------+-------------------+
          valid                                  ValidationError
            |                                          |
   drop ungrounded skills            append error text -> retry (max 3)
            |                                          |
        return obj                          exhausted -> log + raise
```

1. `schema.py` defines `JobPosting`: field names, types and `Field(description=...)` hints. It is the **single source of truth**, used by the API, the eval and the tests.
2. `build_prompt()` embeds the JSON Schema, the field rules and an answer template in the prompt.
3. Optionally (`OllamaClient(structured=True, schema=...)`), the schema is also passed in Ollama's `format` field, so the model's output is forced to match it.
4. The response is parsed and validated. Validators turn null-like text (`"None"`, `"null"`, `"withheld"`, ...) into real `None`.
5. On a validation error, the structured Pydantic error is sent back in a repair prompt. Up to 3 attempts are made, and every attempt is recorded.
6. On success, `drop_ungrounded_skills()` removes any skill that does not appear in the posting text, which stops invented or leaked skills.

## Project structure

```
StructuredExtractionPipeline/
├── schema.py             # JobPosting -- the one schema used by api.py, eval and tests
├── extractor.py          # build_prompt, build_repair_prompt, extract(), drop_ungrounded_skills()
├── clients.py            # FakeClient (scripted, offline) and OllamaClient (local model; optional structured mode)
├── api.py                # FastAPI: POST /api/extract, used by the React frontend
├── frontend/             # React (Vite) UI -- paste a posting, see the extracted JSON
├── nonapi/
│   ├── test_extractor.py # 8 pytest tests for the retry/validation logic (FakeClient, no network)
│   ├── responses.py      # Canned model responses (valid, fenced, wrong types, prose) -- must match schema.py
│   ├── eval_labels_set.py # 6 hand-labeled postings, incl. 2 real scraped ones
│   ├── eval.py           # Scores the eval set in prompt-only and structured mode
│   └── demo.py           # Runs extract() end-to-end against a real or fake client
├── anthropic/            # Standalone experiment: one-shot call to the Claude API (own jobschema.py, no retry loop)
├── Structured_Extraction_Pipeline_NOTES.md
├── PYTHON_CRASH_COURSE.md
└── .env                  # ANTHROPIC_API_KEY for the anthropic/ experiment (git-ignored)
```

> **Keep `nonapi/responses.py` in sync with `schema.py`.** If you add or rename a field, update the canned responses, or the tests will fail.

## Results

All numbers are from `python -m nonapi.eval`: 6 labeled postings, `llama3.2:3b`, temperature 0, scored against the same `schema.py` the app ships. Two consecutive runs gave identical results.

| Metric | Starting point | Final (prompt-only) | Final (structured) |
| --- | --- | --- | --- |
| Passed on 1st attempt | 4/6 | 6/6 | 6/6 |
| Avg attempts per posting | 1.50 | 1.00 | 1.00 |
| Extraction failures | 1 | 0 | 0 |
| title / remote | 6/6 / 6/6 | 6/6 / 6/6 | 6/6 / 6/6 |
| company | 4/6 (`"None"`, `"withheld"` as text) | 6/6 | 6/6 |
| years_experience_min | unstable (0 vs null between runs) | 6/6 | 6/6 |
| Skills recall / precision | sentences as skills, invented skills; precision not measured | 0.83 / 0.83 | 0.83 / 0.83 |

Five of six postings are perfect on every field in both modes.

### What fixed what

| Problem found by the eval | Fix | Where |
| --- | --- | --- |
| Format errors: `"remote": "hybrid"`, truncated JSON, `"7+"` as a number | Schema-enforced structured output, plus a field description defining hybrid = not remote | `clients.py`, `schema.py` |
| Text `"None"` / `"withheld"` instead of null | `field_validator("*")` mapping null-like strings to `None` | `schema.py` |
| "No experience required" flipping between 0 and null | A concrete example in the field description (`'No prior experience required' -> 0`) | `schema.py` |
| Whole sentences returned as skills | A short-name rule plus a before/after example in the description | `schema.py` |
| Example skills (`ci/cd`, `terraform`) leaking into unrelated postings | A grounding check that drops skills not found in the text (whitespace-normalized) | `extractor.py` |
| Template placeholders (`"..."`) copied into answers | Replaced with `<item from the text>` and an instruction never to copy placeholders | `extractor.py` |
| Skills empty whenever qualifications were empty | Removed a description line linking the two fields, and moved `required_skills` before `qualifications` | `schema.py` |
| Recall-only scoring hid invented skills | Added a skill precision score to the eval | `nonapi/eval.py` |

### Lessons learned

- **A schema guarantees shape, not correctness.** Structured output removed every format error, but meaning errors needed descriptions, validators and code checks.
- **For small models, a concrete example in a field's description beats a general rule.** But examples can leak into answers, so pair them with a grounding check in code.
- **Field order matters.** The model writes JSON in schema order and copies from fields it has just written.
- **One prompt change can shift unrelated fields,** so re-run the whole eval after every change, and change one thing per run.
- **Measure precision as well as recall,** or invented values go unnoticed.

### Labeling decisions

- `remote`: true only for fully remote jobs. Hybrid counts as false.
- `years_experience_min`: "no experience required" = 0. It is null only when experience is not mentioned.
- `required_skills`: concrete technologies only, as short names. Licenses, degrees, regulators and soft skills are excluded.
- `company`: null when the company is not named, withheld or confidential.

### Known limitations

- **Non-technical postings:** on the medical director posting, the 3B model lists regulators and programs (`dea`, `samhsa`, `oasas`) as skills. Prompt rules naming them explicitly did not help. A larger model is the likely fix, and is an untested next experiment.
- **The eval scores 5 of 13 fields.** `salary`, `job_type`, `responsibilities`, `qualifications` and the insurance fields are not labeled yet.
- **Small eval set (6 postings):** one example moves a score by about 17 points.

## Requirements

- Python 3.10+
- `pydantic` (v2), `pytest`, `requests`
- `fastapi`, `uvicorn` (for `api.py`)
- Ollama running locally with `llama3.2:3b` pulled (`ollama pull llama3.2:3b`)
- Node/npm (for `frontend/`)
- `anthropic`, `python-dotenv` (only for the `anthropic/` experiment)

## Running things

```bash
# Tests (free -- FakeClient, no network)
pytest nonapi/test_extractor.py -v

# Labeled evaluation, prompt-only vs structured mode (needs `ollama serve`)
python -m nonapi.eval

# End-to-end demo
python -m nonapi.demo

# API + frontend
uvicorn api:app --reload --port 8000     # terminal 1
cd frontend && npm run dev               # terminal 2

# Standalone Anthropic experiment (needs ANTHROPIC_API_KEY in .env)
cd anthropic && python extract.py
```

## Security note

`.env` contains a live `ANTHROPIC_API_KEY`. It is listed in `.gitignore`, so it won't be committed. Treat it as a secret.
