# Policy Answer Checker

A small, dependency-free Python checker for finding claims in an AI answer that are grounded in a reference policy.

## Run

Requires Python 3.10+ and no packages to install.

```powershell
python -m unittest -v
python cli.py --reference policy.txt --answer answer.txt
python cli.py --reference policy.txt --answer answer.txt --check-omissions
```

## Approach

`checker.py` splits both inputs into sentences (and handles newline bullets). Each answer sentence is a claim. It lowercases text, removes common stop words, applies a very small synonym map, and scores a claim against every reference sentence by meaningful-word overlap.

- **supported**: at least 75% of a claim's meaningful words occur in the best reference sentence.
- **partial**: 35–74% occur, so the policy addresses the topic but does not establish all the detail.
- **unsupported**: under 35% occur.
- **contradicts**: the claim substantially overlaps a reference sentence but has conflicting numbers or negation.

The result includes the best matching reference sentence and an explanation. `--check-omissions` optionally looks for policy sentences containing `must`, `required`, `need`, or `only` that the answer does not substantially cover.

## Examples and tests

`examples.py` contains hand-written supported, unsupported, partial, and contradiction cases. `test_checker.py` tests all cases plus sentence splitting and required-fact omission detection.

## Limitations

This is deliberately lexical and deterministic. It can miss genuine paraphrases, mistake coincidental word overlap for support, split a complex sentence poorly, and only detects a narrow set of contradictions. The omission check is especially heuristic: words such as `only` can be used in a non-requirement context. A production version would use semantic retrieval plus a reviewed entailment model, with human review for uncertain cases.
