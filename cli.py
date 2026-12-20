"""Command-line interface for the policy grounding checker."""

import argparse
from pathlib import Path

from checker import check, required_facts_missing


def main() -> None:
    parser = argparse.ArgumentParser(description="Check whether an answer is grounded in a policy.")
    parser.add_argument("--reference", required=True, type=Path, help="Path to the policy text file")
    parser.add_argument("--answer", required=True, type=Path, help="Path to the AI answer text file")
    parser.add_argument("--check-omissions", action="store_true", help="Flag possibly omitted required facts")
    args = parser.parse_args()

    reference = args.reference.read_text(encoding="utf-8")
    answer = args.answer.read_text(encoding="utf-8")
    for result in check(reference, answer):
        print(f"[{result.label.upper()}] {result.claim}")
        print(f"  Evidence: {result.evidence or '(none)'}")
        print(f"  Why: {result.explanation}")

    if args.check_omissions:
        missing = required_facts_missing(reference, answer)
        print("\nPotentially omitted required facts:")
        for fact in missing or ["(none)"]:
            print(f"  - {fact}")


if __name__ == "__main__":
    main()
