# Policy Answer Checker

A small, dependency-free Python checker for finding claims in an AI answer that are grounded in a reference policy.

## Run

Requires Python 3.10+ and no packages to install.

```powershell
python -m unittest -v
python checker.py policy.txt answer.txt
python checker.py policy.txt answer.txt --check-omissions
```

## Approach

`checker.py` splits both inputs into sentences (and handles newline bullets). Each answer sentence is a claim. It also splits a compound sentence at `and` or `but` when both halves contain a time or number, so an invented timing cannot hide behind a supported one. It lowercases text, removes common stop words, applies a very small synonym map, and scores a claim against every reference sentence by meaningful-word overlap. The CLI prints the best match and its score for every verdict.

- **supported**: at least 75% of a claim's meaningful words occur in the best reference sentence.
- **partial**: 35–74% occur, so the policy addresses the topic but does not establish all the detail.
- **unsupported**: under 35% occur.
- **contradicts**: the claim substantially overlaps a reference sentence but has conflicting numbers or negation.

The result includes the best matching reference sentence and an explanation. `--check-omissions` optionally looks for policy sentences containing `must`, `required`, `need`, or `only` that the answer does not substantially cover.

## Examples and tests

`examples.py` contains hand-written supported, unsupported, partial, and contradiction cases. `test_checker.py` tests all cases, compound claim splitting, numeric and negation contradictions, and required-fact omission detection.

## Limitations

This is deliberately lexical and deterministic. It can miss genuine paraphrases (for example, "within a month" versus "30 days"), mistake coincidental word overlap for support, and cannot combine evidence from two separate policy sentences. The negation check also does not understand scope (for example, "not only X but also Y"). The omission check is especially heuristic: words such as `only` can be used in a non-requirement context. A production version would use semantic retrieval plus a reviewed entailment model, with human review for uncertain cases.
