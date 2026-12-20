"""A small, dependency-free policy grounding checker.

The matching here is intentionally heuristic: it is designed to be easy to
inspect and explain, not to replace semantic search or human review.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import re
from pathlib import Path


STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in",
    "is", "it", "of", "on", "or", "our", "that", "the", "their", "then",
    "this", "to", "we", "with", "you", "your", "can", "get", "may", "allowed",
    "also", "will",
}

SYNONYMS = {
    "refunds": "refund",
    "reimbursement": "refund",
    "reimbursements": "refund",
    "refunded": "refund",
    "refundable": "refund",
    "returns": "return",
    "shipping": "ship",
    "ships": "ship",
    "responds": "response",
    "respond": "response",
    "customers": "customer",
    "days": "day",
    "hours": "hour",
}

NEGATIONS = {"no", "not", "never", "cannot", "cant", "without", "non"}
REQUIRED_MARKERS = {"must", "required", "need", "only"}


@dataclass(frozen=True)
class Verdict:
    claim: str
    label: str
    evidence: str
    explanation: str


def split_claims(text: str) -> list[str]:
    """Split prose, bullets, and simple timed compound statements into claims.

    We intentionally only split ``and``/``but`` when both sides mention a
    number or time word.  That catches the common "30 days and 3 days" hidden
    claim without turning every ordinary sentence into fragments.
    """
    pieces = re.split(r"(?:[.!?]+|\r?\n)+", text)
    claims: list[str] = []
    time_or_number = re.compile(r"\b(?:\d+|day|days|hour|hours|week|weeks|month|months|year|years)\b", re.I)
    for piece in pieces:
        piece = piece.strip(" -\t,;:")
        if not piece:
            continue
        halves = re.split(r"\s+(?:and|but)\s+", piece, maxsplit=1, flags=re.I)
        if len(halves) == 2 and all(time_or_number.search(half) for half in halves):
            claims.extend(half.strip(" ,;:") for half in halves)
        else:
            claims.append(piece)
    return claims


def _tokens(text: str) -> set[str]:
    words = re.findall(r"[a-zA-Z0-9]+", text.lower())
    return {SYNONYMS.get(word, word) for word in words if word not in STOP_WORDS}


def _numbers(text: str) -> set[str]:
    return set(re.findall(r"\b\d+(?:\.\d+)?\b", text))


def _has_negation(text: str) -> bool:
    return bool(_tokens(text) & NEGATIONS)


def _score(claim: str, sentence: str) -> float:
    claim_terms = _tokens(claim)
    if not claim_terms:
        return 0.0
    return len(claim_terms & _tokens(sentence)) / len(claim_terms)


def _contradicts(claim: str, sentence: str, overlap: float) -> bool:
    """Catch narrow, high-confidence conflicts: numbers and negation."""
    if overlap < 0.35:
        return False
    claim_numbers, reference_numbers = _numbers(claim), _numbers(sentence)
    if claim_numbers and reference_numbers and claim_numbers != reference_numbers:
        return True
    return _has_negation(claim) != _has_negation(sentence)


def check(reference: str, answer: str) -> list[Verdict]:
    """Return a grounding verdict for every claim in *answer*."""
    reference_sentences = split_claims(reference)
    results: list[Verdict] = []

    for claim in split_claims(answer):
        if not reference_sentences:
            results.append(Verdict(claim, "unsupported", "", "Reference is empty."))
            continue
        evidence = max(reference_sentences, key=lambda sentence: _score(claim, sentence))
        overlap = _score(claim, evidence)

        if _contradicts(claim, evidence, overlap):
            label = "contradicts"
            explanation = "It overlaps the same topic but conflicts on a number or negation."
        elif overlap >= 0.75:
            label = "supported"
            explanation = "Most meaningful claim terms appear in the reference."
        elif overlap >= 0.35:
            label = "partial"
            explanation = "The reference covers part of the claim, but not all of its detail."
        else:
            label = "unsupported"
            explanation = "The reference does not contain enough matching detail."
        results.append(Verdict(claim, label, evidence, explanation))
    return results


def required_facts_missing(reference: str, answer: str) -> list[str]:
    """Return required-looking policy sentences not substantially covered by the answer."""
    answer_claims = split_claims(answer)
    missing = []
    for sentence in split_claims(reference):
        if _tokens(sentence) & REQUIRED_MARKERS:
            coverage = max((_score(sentence, claim) for claim in answer_claims), default=0.0)
            if coverage < 0.75:
                missing.append(sentence)
    return missing


def main() -> None:
    """Run the checker directly: python checker.py policy.txt answer.txt."""
    parser = argparse.ArgumentParser(description="Check whether an answer is grounded in a policy.")
    parser.add_argument("reference", type=Path, help="Path to the policy text file")
    parser.add_argument("answer", type=Path, help="Path to the AI answer text file")
    parser.add_argument("--check-omissions", action="store_true", help="Flag possibly omitted required facts")
    args = parser.parse_args()
    reference = args.reference.read_text(encoding="utf-8")
    answer = args.answer.read_text(encoding="utf-8")

    for result in check(reference, answer):
        print(f"[{result.label.upper()}] {result.claim}")
        print(f"  score: {_score(result.claim, result.evidence):.2f}")
        print(f"  evidence: {result.evidence or '(none)'}")
        print(f"  why: {result.explanation}")
    if args.check_omissions:
        print("\nPotentially omitted required facts:")
        for fact in required_facts_missing(reference, answer) or ["(none)"]:
            print(f"  - {fact}")


if __name__ == "__main__":
    main()
