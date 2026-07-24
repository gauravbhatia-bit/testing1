# Specialist Model Research Spike

## What are we trying to learn?

We want to understand one simple question:

> Is it better for a model to learn a domain by changing its weights, or can a general model do nearly as well when it is given a well-designed external memory and retrieval system?

There are two approaches:

- **Fine-tuning:** teach a general model many examples from one subject. The model changes internally and becomes more specialised.
- **Memory/RAG:** keep the model general, but give it a carefully organised library. Before answering, the system finds useful documents and puts them in the prompt. "RAG" simply means *retrieve useful information, then generate an answer*.

Your job is **not** to build the memory system. Your job is to find a realistic specialist or fine-tuned model that can be used as the comparison point.

## Your task, step by step

### 1. Pick one domain

Choose a subject where specialist knowledge matters. Good examples include:

- checking sustainability or carbon claims;
- verifying energy savings;
- checking green-credit evidence;
- extracting facts from technical documents; or
- another domain with public data and a clear right-or-wrong outcome.

Pick one focused area. Do not try to cover all of sustainability.

### 2. Pick one use case

Describe what a user needs help deciding. For example:

> Given a sustainability claim and its supporting evidence, decide whether the claim is supported.

Write down:

- what goes into the model;
- what the model should return; and
- why the answer matters.

### 3. Choose how to score the answer

This is the **objective function**: the rule used to decide whether an answer is good. Keep it simple and write it down before testing.

For example, if the answer is "supported" or "unsupported," use:

- **primary metric:** macro F1, which rewards getting both classes right;
- **secondary metric:** accuracy, cost, speed, or evidence quality.

The metric should match the real decision. Do not choose a metric only because it gives a nice-looking score.

### 4. Find and compare candidates

Find at least three plausible combinations of model, data, and task. Check:

- Can the model actually be accessed?
- Is the data public and suitable for testing?
- Is the licence clear?
- Can another person repeat the test?
- Is there a risk that the model has already seen the test answers?

Record this in [`outputs/research_matrix.md`](outputs/research_matrix.md), using [`docs/RESEARCH_MATRIX_TEMPLATE.md`](docs/RESEARCH_MATRIX_TEMPLATE.md).

### 5. Run a small research spike

Test the best candidate on a small sample. You are checking whether the idea works, not building a production benchmark.

Record the model version, data source, sample size, instructions, metric, runtime, errors, and limitations. Follow [`docs/CANDIDATE_TEST_PROTOCOL.md`](docs/CANDIDATE_TEST_PROTOCOL.md).

The included synthetic demo only checks that the repository runs. It is not evidence that a real specialist model works.

### 6. Explain the future comparison

Describe how a later experiment would compare:

1. the specialist or fine-tuned model you tested; and
2. a general model using the proposed memory/RAG architecture.

They should receive the same test questions and be judged with the same metrics. Explain what "close enough" would mean before seeing the final results. Use [`docs/BENCHMARK_DESIGN_TEMPLATE.md`](docs/BENCHMARK_DESIGN_TEMPLATE.md).

## Keep a simple research log

Copy [`docs/ASSUMPTIONS_TEMPLATE.md`](docs/ASSUMPTIONS_TEMPLATE.md) to `outputs/assumptions.md` and record decisions, unknowns, and changes of direction.

Use the team checkpoints in [`docs/WORKING_WITH_US.md`](docs/WORKING_WITH_US.md):

- **kickoff:** what you understood and what you will investigate;
- **direction check:** your chosen domain, use case, candidate, test, and main risk;
- **final risk check:** your conclusion, confidence, and biggest limitation.

## What to deliver

See [`SUBMISSION_CHECKLIST.md`](SUBMISSION_CHECKLIST.md). The important outputs are:

- a short recommendation;
- a comparison of candidates;
- a small reproducible test;
- machine-readable results;
- a final report; and
- a proposed follow-up comparison.

Use [`report/FINAL_REPORT_TEMPLATE.md`](report/FINAL_REPORT_TEMPLATE.md) for the report structure.

## Setup and checks

Python 3.10+ is required.

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
make check
make smoke
```

`make check` runs formatting, linting, and tests. `make smoke` runs the small synthetic example and creates demo files in `outputs/` and `report/`.

Before changing code, read [`AGENTS.md`](AGENTS.md) and [`CONTRIBUTING.md`](CONTRIBUTING.md). For the full brief, read [`CHALLENGE.md`](CHALLENGE.md).

## Reproducing the energy-savings verification spike

### Setup

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
python -m pip install transformers datasets torch
```

(`scikit-learn` is already included via the `[dev]` extra; `transformers`, `datasets`, and `torch`
are additional requirements specific to the real spike and are not part of `[dev]` — install them
as a separate step as shown above.)

### Repository smoke test (proves plumbing only — not candidate evidence)

```bash
make check
make smoke
```

### Run the energy-savings verification spike

```bash
python src/spike.py --sample-size 60 --seed 0 --output outputs/results.json
```

Expected behavior:
- Downloads CLIMATE-FEVER (test split) and `amandakonet/climatebert-fact-checking` from the
  Hugging Face Hub on first run (cached afterward).
- Prints diagnostic lines showing the dataset's label order, how many claims matched the strict
  energy-savings phrase filter (currently 27 out of 1535 total in the test split), and the
  model's raw output labels — check these if label mapping ever looks wrong (see "Known issues"
  below).
- Writes predictions and metrics to `outputs/results.json`.
- Fails loudly (non-zero exit, error message) rather than writing a misleading result if gold or
  predicted labels collapse to a single class.
- If `--sample-size` exceeds the number of genuinely on-topic matches (currently 27), the script
  warns and uses all available matches rather than failing.

**Note (Windows):** you may see `UserWarning`s about symlinks not being supported in the Hugging
Face cache. These are harmless — caching still works, just without symlink deduplication. Ignore
unless disk space is a concern.

### Inspect results

```bash
python -c "
import json
data = json.load(open('outputs/results.json'))
print(json.dumps(data['metrics'], indent=2))
"
```

For a confusion matrix breakdown:

```bash
python -c "
import json, collections
data = json.load(open('outputs/results.json'))
conf = collections.Counter((p['gold_label'], p['predicted_label']) for p in data['predictions'])
for k, v in sorted(conf.items()):
    print(k, v)
"
```

### Known issues encountered during development

- `amandakonet/climatebert-fact-checking`'s model config does not self-describe its output labels
  (`config.id2label` returns generic `LABEL_0`/`LABEL_1`/`LABEL_2`). The correct mapping
  (`entailment`/`contradiction`/`neutral` in that index order) is documented only in the model
  card's usage example, not in the config — this is hardcoded in `src/spike.py` with the source
  and check date recorded in a comment.
- An earlier, broader keyword filter (single words like "emissions," "carbon," "solar") pulled in
  a meaningful number of off-topic general climate-science claims alongside genuinely
  energy-specific ones. The current `STRICT_PHRASES` filter in `src/spike.py` requires
  multi-word energy-savings-specific phrases instead, and scans the full dataset before sampling
  rather than stopping early. This raised on-topic purity but also revealed a more serious
  finding — see below.

### Measured result (n=27, strict energy-savings phrase filter, seed=0)

Macro F1: 0.3636. Accuracy: 0.4444. **The model detected zero of eight genuinely refuted
energy-savings claims correctly** (REFUTES recall = 0.00), defaulting to NOT_ENOUGH_INFO every
time. An earlier, broader-sample test (n=40, since superseded) showed a less severe version of
this same pattern (REFUTES recall 0.30) and a more favorable macro F1 (0.616) — the corrected,
cleanly-filtered sample revealed the true severity. Full confusion matrix and error analysis in
`docs/candidate_test_record.md` and `report/final_report.md`.

**Correction note:** this section originally stated macro F1 0.378 and accuracy 0.481. These were
transcription errors from an earlier manual recount that did not match the script's actual
output. The corrected figures (0.3636 / 0.4444) were verified by reading `outputs/results.json`'s
own `metrics` field directly and by an independent local rerun of the command above, which
reproduced the identical result end-to-end. The REFUTES finding (0/8, recall 0.00) is unaffected.
