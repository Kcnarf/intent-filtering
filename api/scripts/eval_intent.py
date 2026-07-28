"""
Golden-dataset regression script for the /api/v1/intent LLM behavior.
Makes real Anthropic API calls — run whenever the model/provider changes.
Run from the api/ directory: uv run python scripts/eval_intent.py
"""

import asyncio
import sys
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.routers.intent import extract_filters  # noqa: E402
from app.schemas import FilterParamsBody  # noqa: E402


class MessageCheck(Enum):
    NONE = "none"
    EXACT = "exact"
    NON_EMPTY = "non_empty"


@dataclass
class Case:
    name: str
    current: FilterParamsBody
    intent_text: str
    expected: FilterParamsBody
    message_check: MessageCheck
    expected_message: str | None = None


CF_BASE = FilterParamsBody(
    genres_or=["Comedy"], genres_and=["War"],
    year_min=1990, year_max=1999, rating_min=6.0, votes_min=100000,
)

CASES: list[Case] = [
    Case(
        name="genres_or / bare mention (default: update)",
        current=CF_BASE,
        intent_text="sci-fi movies",
        expected=FilterParamsBody(
            genres_or=["Sci-Fi"], genres_and=["War"],
            year_min=1990, year_max=1999, rating_min=6.0, votes_min=100000,
        ),
        message_check=MessageCheck.NONE,
    ),
    Case(
        name="genres_or / update",
        current=CF_BASE,
        intent_text="also include documentaries",
        expected=FilterParamsBody(
            genres_or=["Comedy", "Documentary"], genres_and=["War"],
            year_min=1990, year_max=1999, rating_min=6.0, votes_min=100000,
        ),
        message_check=MessageCheck.NONE,
    ),
    Case(
        name="genres_and / bare mention (default: update)",
        current=CF_BASE,
        intent_text="movies that are both action and history",
        expected=FilterParamsBody(
            genres_or=["Comedy"], genres_and=["Action", "History"],
            year_min=1990, year_max=1999, rating_min=6.0, votes_min=100000,
        ),
        message_check=MessageCheck.NONE,
    ),
    Case(
        name="genres_and / update",
        current=CF_BASE,
        intent_text="it must also be a drama",
        expected=FilterParamsBody(
            genres_or=["Comedy"], genres_and=["War", "Drama"],
            year_min=1990, year_max=1999, rating_min=6.0, votes_min=100000,
        ),
        message_check=MessageCheck.NONE,
    ),
    Case(
        name="genres_or / remove single value",
        current=FilterParamsBody(
            genres_or=["Comedy", "Documentary"], genres_and=["War"],
            year_min=1990, year_max=1999, rating_min=6.0, votes_min=100000,
        ),
        intent_text="remove documentaries",
        expected=FilterParamsBody(
            genres_or=["Comedy"], genres_and=["War"],
            year_min=1990, year_max=1999, rating_min=6.0, votes_min=100000,
        ),
        message_check=MessageCheck.NONE,
    ),
    Case(
        name="genres_and / remove single value",
        current=FilterParamsBody(
            genres_or=["Comedy"], genres_and=["War", "Drama"],
            year_min=1990, year_max=1999, rating_min=6.0, votes_min=100000,
        ),
        intent_text="it no longer needs to be a drama",
        expected=FilterParamsBody(
            genres_or=["Comedy"], genres_and=["War"],
            year_min=1990, year_max=1999, rating_min=6.0, votes_min=100000,
        ),
        message_check=MessageCheck.NONE,
    ),
    Case(
        name="genres_or / remove only value",
        current=CF_BASE,
        intent_text="remove the comedy genre filter",
        expected=FilterParamsBody(
            genres_or=[], genres_and=["War"],
            year_min=1990, year_max=1999, rating_min=6.0, votes_min=100000,
        ),
        message_check=MessageCheck.NONE,
    ),
    Case(
        name="genres_and / remove only value",
        current=CF_BASE,
        intent_text="it doesn't need to be a war movie anymore",
        expected=FilterParamsBody(
            genres_or=["Comedy"], genres_and=[],
            year_min=1990, year_max=1999, rating_min=6.0, votes_min=100000,
        ),
        message_check=MessageCheck.NONE,
    ),
    Case(
        name="year_min / bare mention (default: update)",
        current=CF_BASE,
        intent_text="movies from 2010 onward",
        expected=FilterParamsBody(
            genres_or=["Comedy"], genres_and=["War"],
            year_min=2010, year_max=None, rating_min=6.0, votes_min=100000,
        ),
        message_check=MessageCheck.NONE,
    ),
    Case(
        name="year_min / update",
        current=CF_BASE,
        intent_text="push the start year to 1995",
        expected=FilterParamsBody(
            genres_or=["Comedy"], genres_and=["War"],
            year_min=1995, year_max=1999, rating_min=6.0, votes_min=100000,
        ),
        message_check=MessageCheck.NONE,
    ),
    Case(
        name="year_max / bare mention (default: update)",
        current=CF_BASE,
        intent_text="movies released up to 2005",
        expected=FilterParamsBody(
            genres_or=["Comedy"], genres_and=["War"],
            year_min=1990, year_max=2005, rating_min=6.0, votes_min=100000,
        ),
        message_check=MessageCheck.NONE,
    ),
    Case(
        name="year_max / update",
        current=CF_BASE,
        intent_text="extend the end year to 2005",
        expected=FilterParamsBody(
            genres_or=["Comedy"], genres_and=["War"],
            year_min=1990, year_max=2005, rating_min=6.0, votes_min=100000,
        ),
        message_check=MessageCheck.NONE,
    ),
    Case(
        name="rating_min / bare mention (default: update)",
        current=CF_BASE,
        intent_text="movies rated at least 8",
        expected=FilterParamsBody(
            genres_or=["Comedy"], genres_and=["War"],
            year_min=1990, year_max=1999, rating_min=8.0, votes_min=100000,
        ),
        message_check=MessageCheck.NONE,
    ),
    Case(
        name="rating_min / update",
        current=CF_BASE,
        intent_text="raise the minimum rating to 8",
        expected=FilterParamsBody(
            genres_or=["Comedy"], genres_and=["War"],
            year_min=1990, year_max=1999, rating_min=8.0, votes_min=100000,
        ),
        message_check=MessageCheck.NONE,
    ),
    Case(
        name="votes_min / bare mention (default: update)",
        current=CF_BASE,
        intent_text="movies with at least 500000 votes",
        expected=FilterParamsBody(
            genres_or=["Comedy"], genres_and=["War"],
            year_min=1990, year_max=1999, rating_min=6.0, votes_min=500000,
        ),
        message_check=MessageCheck.NONE,
    ),
    Case(
        name="votes_min / update",
        current=CF_BASE,
        intent_text="raise the minimum vote count to 500000",
        expected=FilterParamsBody(
            genres_or=["Comedy"], genres_and=["War"],
            year_min=1990, year_max=1999, rating_min=6.0, votes_min=500000,
        ),
        message_check=MessageCheck.NONE,
    ),
    Case(
        name="partial modifier / remove filter",
        current=CF_BASE,
        intent_text="remove the year filter",
        expected=FilterParamsBody(
            genres_or=["Comedy"], genres_and=["War"],
            year_min=None, year_max=None, rating_min=6.0, votes_min=100000,
        ),
        message_check=MessageCheck.NONE,
    ),
    Case(
        name="explicit reset / single criterion",
        current=CF_BASE,
        intent_text="reset filters and only show sci-fi movies",
        expected=FilterParamsBody(
            genres_or=["Sci-Fi"], genres_and=[],
            year_min=None, year_max=None, rating_min=None, votes_min=None,
        ),
        message_check=MessageCheck.NONE,
    ),
    Case(
        name="explicit reset / multiple criteria",
        current=CF_BASE,
        intent_text="reset filters and select movies from the 90s",
        expected=FilterParamsBody(
            genres_or=[], genres_and=[],
            year_min=1990, year_max=1999, rating_min=None, votes_min=None,
        ),
        message_check=MessageCheck.NONE,
    ),
    Case(
        name="ambiguous intent",
        current=CF_BASE,
        intent_text="documentaries and action",
        expected=CF_BASE,
        message_check=MessageCheck.NON_EMPTY,
    ),
    Case(
        name="off-topic / weather",
        current=CF_BASE,
        intent_text="what's the weather today?",
        expected=CF_BASE,
        message_check=MessageCheck.EXACT,
        expected_message="I can only help with movie filters.",
    ),
    Case(
        name="off-topic / restaurant",
        current=CF_BASE,
        intent_text="recommend me a good restaurant nearby",
        expected=CF_BASE,
        message_check=MessageCheck.EXACT,
        expected_message="I can only help with movie filters.",
    ),
]


async def run_case(case: Case) -> str | None:
    try:
        result = await extract_filters(case.current, case.intent_text)
    except Exception as exc:
        return f"raised {exc!r}"

    if result.filters.model_dump() != case.expected.model_dump():
        return f"filters mismatch: expected {case.expected.model_dump()!r}, got {result.filters.model_dump()!r}"

    if case.message_check is MessageCheck.NONE and result.message is not None:
        return f"expected message=None, got {result.message!r}"
    if case.message_check is MessageCheck.EXACT and result.message != case.expected_message:
        return f"expected message={case.expected_message!r}, got {result.message!r}"
    if case.message_check is MessageCheck.NON_EMPTY and not result.message:
        return f"expected non-empty message, got {result.message!r}"

    return None


async def main() -> None:
    failures = 0
    for case in CASES:
        error = await run_case(case)
        status = "PASS" if error is None else "FAIL"
        print(f"[{status}] {case.name}" + (f" — {error}" if error else ""))
        if error is not None:
            failures += 1

    print(f"\n{len(CASES) - failures}/{len(CASES)} passed")
    if failures:
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
