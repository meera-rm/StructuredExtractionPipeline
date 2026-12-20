"""Run: python eval.py

Runs every (text, expected) pair in eval_labels_set.py through extract() and
scores the result field by field. This is the difference between
"I found two bugs by hand" and "I built a way to systematically find bugs."
"""

from __future__ import annotations

from nonapi.eval_labels_set import EXAMPLES
from clients import OllamaClient
from extractor import ExtractionFailed, extract # type: ignore
from schema import JobPosting
import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)-8s %(message)s")

EXACT_FIELDS = ["title", "company", "remote", "years_experience_min"]

class CountingClient:
    """Wraps any client and counts how many times complete() is called."""
    def __init__(self, inner):
        self.inner = inner
        self.calls = 0

    def complete(self, prompt):
        self.calls += 1
        return self.inner.complete(prompt)

    
def score_skills(actual: list[str], expected: list[str]):
    """Returns (recall, precision, missing, extra).
    recall    = share of expected skills that were found
    precision = share of returned skills that were correct (penalises invented ones)
    """
    actual_set = set(a.lower().strip() for a in actual)
    expected_set = set(e.lower().strip() for e in expected)

    matched = actual_set & expected_set
    missing = expected_set - actual_set
    extra = actual_set - expected_set

    recall = len(matched) / len(expected_set) if expected_set else (1.0 if not actual_set else 0.0)
    precision = len(matched) / len(actual_set) if actual_set else (1.0 if not expected_set else 0.0)
    return recall, precision, missing, extra


def run_eval(client) -> None: # type: ignore
    field_hits = {f: 0 for f in EXACT_FIELDS}
    field_total = {f: 0 for f in EXACT_FIELDS}
    skill_scores = []
    skill_precisions = []
    failures = []
    attempts_per_example = []
  
    
    for i, (text, expected) in enumerate(EXAMPLES, start=1): # type: ignore
        print(f"\n{'=' * 60}")
        print(f"Example {i}/{len(EXAMPLES)}") # type: ignore
        print("=" * 60)
        counter = CountingClient(client)          # fresh count for this example
        
        try:
            #result = extract(text, JobPosting, client) # type: ignore
            result = extract(text, JobPosting, counter)
        except ExtractionFailed as e:
            print(f"  EXTRACTION FAILED after {len(e.attempts)} attempts") # type: ignore
            for a in e.attempts: # type: ignore
                print(f"    attempt {a['attempt']}: {str(a.get('error',''))[:200]}") # type: ignore
            failures.append(i) # type: ignore
            attempts_per_example.append(counter.calls)
            continue

        attempts_per_example.append(counter.calls)
        print(f"  attempts used: {counter.calls}")
        result_dict = result.model_dump()
        
    

        for field in EXACT_FIELDS:
            field_total[field] += 1
            actual_val = result_dict.get(field) # type: ignore
            expected_val = expected.get(field) # type: ignore
            ok = actual_val == expected_val  # type: ignore
            field_hits[field] += int(ok) # type: ignore
            mark = "OK" if ok else "MISS"
            print(f"  [{mark:4}] {field:22} actual={actual_val!r:30} expected={expected_val!r}")

        #score,
        recall, precision, missing, extra = score_skills( # type: ignore
            result_dict.get("required_skills", []), expected.get("required_skills", []) # type: ignore
        )
        #skill_scores.append(score) # type: ignore
        skill_scores.append(recall) 
        skill_precisions.append(precision)
        #mark = "OK" if score == 1.0 else "PART" if score > 0 else "MISS"
        mark = "OK" if recall == 1.0 and precision == 1.0 else "PART" if recall > 0 else "MISS"
        
        #print(f"  [{mark:4}] required_skills        score={score:.2f}")
        print(f"  [{mark:4}] required_skills        recall={recall:.2f} precision={precision:.2f}")
        if missing:
            print(f"         missing: {sorted(missing)}") # type: ignore
        if extra:
            print(f"         extra:   {sorted(extra)}") # type: ignore

    print(f"\n{'=' * 60}")
    print("SUMMARY")
    print("=" * 60)
    for field in EXACT_FIELDS:
        hits, total = field_hits[field], field_total[field]
        pct = 100 * hits / total if total else 0
        print(f"  {field:22} {hits}/{total}  ({pct:.0f}%)")

    if skill_scores:
        avg = sum(skill_scores) / len(skill_scores) # type: ignore
        print(f"  {'skills recall (avg)':22} {avg:.2f}")

    if skill_precisions:
        print(f"  {'skills precision (avg)':22} {sum(skill_precisions) / len(skill_precisions):.2f}")
    
    first_try = sum(1 for n in attempts_per_example if n == 1)
    avg = sum(attempts_per_example) / len(attempts_per_example)
    print(f"  {'passed on 1st attempt':22} {first_try}/{len(attempts_per_example)}")
    print(f"  {'avg attempts':22} {avg:.2f}")

    if failures:
        print(f"\n  Extraction raised ExtractionFailed on examples: {failures}")


if __name__ == "__main__":


    #run_eval(OllamaClient("llama3.2"))
    #run_eval(OllamaClient("llama3.2", structured=True,schema=JobPosting.model_json_schema()))

    schema = JobPosting.model_json_schema()
    for label, client in [
        ("PROMPT-ONLY", OllamaClient("llama3.2:3b")),
        ("STRUCTURED",  OllamaClient("llama3.2:3b", structured=True, schema=schema)),
    ]:
        print(f"\n\n######## {label} ########")
        run_eval(client)