# Challenge Brief

## Your mission

Identify a publicly accessible domain-specialist or fine-tuned model that can serve as a credible baseline in a future comparison against a general-purpose model supported by an external memory and retrieval architecture.

You own the choice of use case. Possible directions include carbon savings, energy efficiency, green-credit validation, sustainability claim verification, or another measurable knowledge-intensive task.

## Required work

### 1. Frame the benchmark

Define:

- the use case and user decision being supported;
- the model input and expected output;
- the objective function;
- the primary metric and at least one secondary metric;
- what “approaching specialist performance” should mean;
- why the comparison is useful rather than merely convenient.

### 2. Research candidates

Investigate multiple plausible combinations of:

- specialist/fine-tuned model;
- dataset or test-set source;
- evaluation method;
- task type: classification, extraction, ranking, verification, generation, forecasting, or another justified form.

Record why you selected one direction and rejected the others. Verify model accessibility, reproducibility, licensing constraints, data provenance, and likely train/test contamination where possible.

### 3. Run lightweight technical tests

Write minimal code that demonstrates whether your selected model, dataset, and evaluation path are workable.

A good test may use a small sample. It should prove the method, not simulate a production benchmark. Capture:

- setup and dependencies;
- sample size;
- runtime environment;
- metric calculation;
- errors or failed approaches;
- enough output for another person to reproduce your result.

Do not spend the challenge building infrastructure.

### 4. Design the later comparison

Propose how a future benchmark should compare:

- the selected specialist/fine-tuned baseline; and
- a general model supported by an external memory and retrieval system.

Include controls for fairness, such as shared test data, prompt/version recording, repeated runs, cost, latency, evidence quality, and reproducibility.

### 5. Synthesize visually

Create a concise visual report that includes:

- problem and chosen use case;
- candidates considered;
- selected baseline and rationale;
- test setup and results;
- metrics and limitations;
- proposed future benchmark;
- recommendation and confidence level.

A polished slide deck is not required. A clear HTML, PDF, Markdown report, or compact notebook export is acceptable.

## Scope boundaries

You are **not** expected to:

- implement the external memory or retrieval architecture;
- fine-tune a new production model;
- create a large custom dataset;
- run expensive or exhaustive experiments;
- infer confidential company information;
- conceal uncertainty to make the result look complete.

## What strong work looks like

Strong work is narrow, reproducible, commercially meaningful, and explicit about uncertainty. It distinguishes a convincing demo from a valid benchmark and surfaces information gaps before they create wasted work.
