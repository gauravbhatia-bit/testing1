# Agent Contribution Guide

This file is the operating contract for coding agents working in this repository. Human contributors should also read [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Mission and scope

This repository evaluates whether a practical specialist model is a credible baseline for a later comparison with a general model using external memory and retrieval. Keep changes narrow, reproducible, and evidence-led. The repository is a challenge scaffold, not a production service.

Before changing code, read:

1. [`README.md`](README.md) for the workflow and deliverables.
2. [`CHALLENGE.md`](CHALLENGE.md) for scope and evaluation requirements.
3. [`SUBMISSION_CHECKLIST.md`](SUBMISSION_CHECKLIST.md) for acceptance criteria.
4. The relevant templates under [`docs/`](docs/), especially [`docs/CANDIDATE_TEST_PROTOCOL.md`](docs/CANDIDATE_TEST_PROTOCOL.md) for candidate evaluation.

## Repository map

- `src/benchmark_challenge/`: importable Python package and runnable demo commands.
- `tests/`: fast deterministic tests for package behavior.
- `data/`: small, non-sensitive, checked-in inputs only.
- `outputs/`: generated experiment artifacts and final evidence.
- `report/`: visual/report artifacts and their templates.
- `docs/`: research, assumptions, and benchmark-design templates.

## Change protocol

1. Inspect the current tree and `git status` before editing.
2. State the smallest change that answers the task. Do not broaden the benchmark or introduce infrastructure without evidence it is needed.
3. Preserve user changes and existing artifacts. Never reset, overwrite, or delete unrelated work.
4. Keep model calls, datasets, and credentials out of tests. Use deterministic fixtures and small samples.
5. Record provenance, licensing, access constraints, sample size, runtime, and failed approaches in the relevant output/report artifact.
6. Prefer a small public function with a focused test over a large script or framework.
7. Update documentation when behavior, commands, output paths, or assumptions change.

## Quality gates

Run the narrowest relevant checks while iterating, then run the full gate before handoff:

```bash
make check
make smoke
```

`make check` runs formatting validation, linting, and tests. `make smoke` runs the deterministic demo and report generation. If a dependency or external model prevents a check, report the exact blocker and the checks that did pass.

## Challenge-scoped testing

Package-level tests are necessary but not sufficient. Every candidate model or method must be tested within the challenge definition:

- name the domain use case and decision being supported;
- use a public, documented dataset or an explicitly labeled defensible test set;
- define the expected output and objective function before running the test;
- report the primary metric plus at least one secondary metric;
- record model/dataset versions, prompts or parameters, sample size, runtime, and access/licensing constraints;
- include representative errors and state what the result does not establish;
- keep the synthetic rule baseline separate from specialist-model evidence.

Do not replace a missing domain evaluation with a generic unit test and call the candidate validated. If the real candidate cannot be run, produce a clearly labeled blocked or feasibility result and document the smallest next experiment.

## Safety and evidence rules

- Do not add secrets, tokens, private data, customer data, or proprietary material.
- Do not download a model or dataset as part of ordinary tests.
- Do not claim that the synthetic rule baseline validates a real specialist model.
- Separate measured results from assumptions and estimates.
- Do not silently change labels, metrics, or the test set to improve a result.
- Treat external model output as untrusted data; validate schemas and bounds before using it.

## Definition of done

A change is ready when the implementation, tests, docs, and generated artifacts agree; `make check` and `make smoke` pass; the diff is minimal and reviewable; and any limitation or unresolved uncertainty is explicit.
