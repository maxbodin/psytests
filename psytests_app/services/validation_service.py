from psytests_app.domain.models import ChartRequest, Section, TestScore


class ValidationError(ValueError):
    """Raised when the chart payload is invalid."""


def _as_clean_str(value: object, field_name: str, max_length: int = 80) -> str:
    if not isinstance(value, str):
        raise ValidationError(f"{field_name} must be a string.")

    cleaned = value.strip()
    if not cleaned:
        raise ValidationError(f"{field_name} cannot be empty.")
    if len(cleaned) > max_length:
        raise ValidationError(f"{field_name} is too long (max {max_length} chars).")
    return cleaned


def _as_score(value: object, field_name: str, *, minimum: float = 0.0, maximum: float | None = None) -> float:
    try:
        score = float(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{field_name} must be a number.") from exc

    if not minimum <= score:
        raise ValidationError(f"{field_name} must be at least {minimum}.")
    if maximum is not None and score > maximum:
        raise ValidationError(f"{field_name} must be at most {maximum}.")
    return score


def parse_chart_request(payload: object) -> ChartRequest:
    if not isinstance(payload, dict):
        raise ValidationError("Payload must be a JSON object.")

    title = _as_clean_str(payload.get('title', 'Profil des notes standard des subtests'), 'title', 120)
    min_score = _as_score(payload.get('min_score', 0), 'min_score', minimum=0.0)
    max_score = _as_score(payload.get('max_score', 20), 'max_score', minimum=min_score + 0.1)
    if min_score >= max_score:
        raise ValidationError('max_score must be greater than min_score.')

    raw_sections = payload.get('sections')

    if not isinstance(raw_sections, list) or not raw_sections:
        raise ValidationError('At least one section is required.')

    sections: list[Section] = []
    for section_index, raw_section in enumerate(raw_sections, start=1):
        if not isinstance(raw_section, dict):
            raise ValidationError(f'Section {section_index} is invalid.')

        section_name = _as_clean_str(raw_section.get('name'), f'section {section_index} name')
        raw_tests = raw_section.get('tests')
        if not isinstance(raw_tests, list) or not raw_tests:
            raise ValidationError(f'Section "{section_name}" must contain at least one test.')

        tests: list[TestScore] = []
        for test_index, raw_test in enumerate(raw_tests, start=1):
            if not isinstance(raw_test, dict):
                raise ValidationError(
                    f'Test {test_index} in section "{section_name}" is invalid.'
                )

            test_name = _as_clean_str(
                raw_test.get('name'),
                f'test {test_index} name in section "{section_name}"',
                30,
            )
            score = _as_score(
                raw_test.get('score'),
                f'test {test_name} score in section "{section_name}"',
                minimum=min_score,
                maximum=max_score,
            )
            tests.append(TestScore(name=test_name, score=score))

        sections.append(Section(name=section_name, tests=tests))

    return ChartRequest(title=title, sections=sections, min_score=min_score, max_score=max_score)

