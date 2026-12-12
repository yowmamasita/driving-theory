#!/usr/bin/env python3
"""Filter a driving-theory question bank. Run from a checkout of
https://github.com/yowmamasita/driving-theory or pass a downloaded JSON bank.

    python3 filter_questions.py --list
    python3 filter_questions.py A2 > questions_a2.json
    python3 filter_questions.py C1 --bank driving_theory_questions_de.json > fragen_c1.json

By default, follow the published B files and include all part 1 questions.
Use --specific-only to select only the part 2 questions tagged for the class.
The output reflects this dataset, not an official exam syllabus.
"""
import argparse
import json
from pathlib import Path


def license_classes(questions):
    return sorted({
        tag for q in questions
        if q["question_id"].startswith("2.")
        for tag in q["licenses"]
    })


def filter_questions(questions, tag, specific_only=False):
    """Keep the original order, including all common questions by default."""
    return [
        q for q in questions
        if (not specific_only and q["question_id"].startswith("1."))
        or (q["question_id"].startswith("2.") and tag in q["licenses"])
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("license", nargs="?", help="Licence class, e.g. A2, B, C1 or Mofa")
    action.add_argument("--list", action="store_true", help="List licence classes and question counts")
    parser.add_argument("--bank", type=Path, default=Path("driving_theory_questions.json"))
    parser.add_argument("--specific-only", action="store_true", help="Omit part 1")
    args = parser.parse_args()
    try:
        questions = json.loads(args.bank.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    if not isinstance(questions, list) or not questions or not all(
        isinstance(q, dict) and isinstance(q.get("question_id"), str)
        and q["question_id"].startswith(("1.", "2."))
        and isinstance(q.get("licenses"), list) and all(isinstance(t, str) for t in q["licenses"])
        for q in questions
    ):
        parser.error("Expected a driving-theory JSON question bank")
    tags = license_classes(questions)
    if args.list:
        for tag in tags:
            print(tag, len(filter_questions(questions, tag, args.specific_only)), sep="\t")
        return
    selected = next((t for t in tags if t.casefold() == args.license.casefold()), None)
    if not selected:
        parser.error("Choose one of " + ", ".join(tags))
    result = filter_questions(questions, selected, args.specific_only)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
