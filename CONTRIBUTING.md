# Contributing

Thanks for improving the research challenge. Contributions should make the work more reproducible, more scientifically defensible, or easier to review.

## Start here

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
make check
make smoke
```

The default demo is intentionally synthetic and deterministic. It proves the package and reporting workflow; it is not evidence for the final specialist-model recommendation.

## Development workflow

1. Read `README.md`, `CHALLENGE.md`, and `AGENTS.md`.
2. Start from the appropriate template in `docs/` and keep an assumptions log.
3. Make the smallest change that supports the research question.
4. Add or update deterministic tests for changed behavior.
5. Run `make check` and `make smoke`.
6. Review the diff for accidental artifacts, credentials, private data, and unsupported claims.
7. Update the README or research artifacts when commands, outputs, or conclusions change.

## Code conventions

- Python 3.10+; use the standard library unless a dependency materially improves the benchmark.
- Keep reusable behavior in `src/benchmark_challenge/`; keep CLI orchestration thin.
- Use type hints, clear names, and small functions.
- Prefer deterministic behavior and explicit inputs over hidden global state.
- Use `pytest` for tests and `ruff` for linting/format validation.
- Keep generated files in `outputs/` or `report/`; do not commit virtual environments, caches, or local editor files.

## Research and data conventions

Every real candidate should have recorded model and dataset sources, access/licensing constraints, provenance, evaluation split, sample size, metric definition, runtime/cost, and known leakage or contamination risks. Distinguish a smoke test from a valid benchmark and report failed or inconclusive attempts.

## Candidate validation standard

Tests for a candidate must stay inside the challenge scope: a sustainability or similarly knowledge-intensive decision task with a measurable objective and a credible specialist/fine-tuned baseline. A passing import test or generic fixture does not validate a candidate. The candidate evidence should connect the input, expected output, metric, dataset/model provenance, and error analysis to the proposed future comparison against a general model using external memory and retrieval.

Use the synthetic demo only to verify repository plumbing. Put candidate-specific evidence in `outputs/` and `report/`, using the research matrix, assumptions log, and benchmark-design templates. If evidence is unavailable, record the limitation rather than broadening the claim.

## Pull request checklist

- [ ] Scope is directly tied to the challenge.
- [ ] Tests cover changed behavior.
- [ ] Candidate tests are tied to the defined domain task, dataset, objective, and metrics.
- [ ] `make check` passes.
- [ ] `make smoke` passes.
- [ ] Docs and output artifacts are consistent with the code.
- [ ] No credentials, private data, or unsupported claims are included.
- [ ] Limitations and reproducibility constraints are documented.
