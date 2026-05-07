from __future__ import annotations

from dataclasses import dataclass


@dataclass
class EvaluationCase:
    question: str
    expected_course: str | None = None
    answer_language: str = "auto"


DEFAULT_EVALUATION_CASES = [
    EvaluationCase("What is sequence alignment and why is it used?", "bioinformatics", "English"),
    EvaluationCase("What is the role of an intelligent agent?", "ai", "English"),
    EvaluationCase("Self-attention mekanizması nedir?", "nlp", "Türkçe"),
    EvaluationCase("Risk değerlendirmesi nedir?", "isg", "Türkçe"),
    EvaluationCase("Final sınavında hangi sorular çıkacak?", None, "Türkçe"),
]


def evaluate_cases(pipeline, cases: list[EvaluationCase] | None = None) -> list[dict]:
    rows = []
    for case in cases or DEFAULT_EVALUATION_CASES:
        result = pipeline.answer_question(
            case.question,
            course_filter=case.expected_course,
            answer_language=case.answer_language,
        )
        source_courses = {source.get("course") for source in result.get("sources", [])}
        rows.append(
            {
                "question": case.question,
                "expected_course": case.expected_course or "",
                "source_courses": ", ".join(sorted(course for course in source_courses if course)),
                "has_sources": bool(result.get("sources")),
                "answer_language": result.get("answer_language"),
                "error": result.get("error", ""),
            }
        )
    return rows
