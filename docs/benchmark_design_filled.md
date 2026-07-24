# Future Benchmark Design

## Hypothesis

A general-purpose model equipped with a well-designed external memory / retrieval system over a
relevant evidence corpus can approach the performance of a domain-fine-tuned specialist model on
energy-savings claim verification, without the cost of fine-tuning a dedicated model.

## Systems compared

### Specialist baseline

`amandakonet/climatebert-fact-checking` (ClimateBERT fine-tuned on CLIMATE-FEVER), tested in this
spike. Fixed weights, no retrieval — the model relies entirely on the evidence passed directly in
the input.

### General model with external memory and retrieval

A general-purpose LLM (not fine-tuned for this domain) paired with a retrieval system that indexes
the same evidence corpus (or a comparable energy-savings evidence corpus) and retrieves relevant
passages before generation. The retrieval and memory system is out of scope for this spike to
build (per CHALLENGE.md scope boundaries) but must exist before this comparison can run.

## Controlled variables

- **Test set:** the same curated energy-savings claim set (see "Minimum viable benchmark" below
  for the near-term version; a stricter, manually curated set than this spike's keyword-filtered
  sample).
- **Prompt/instruction version:** fixed and recorded verbatim for both systems; identical task
  framing (SUPPORTS / REFUTES / NOT_ENOUGH_INFO) given to both.
- **Model version:** exact checkpoint/revision hash recorded for the specialist; exact model
  name + version recorded for the general model.
- **Generation settings:** deterministic decoding (temperature 0 or greedy) for both systems where
  applicable.
- **Number of repeated runs:** minimum 3 repeated runs per system to estimate variance — this
  spike used only 1 run, which is a known limitation to correct in the real comparison.
- **Hardware/API environment:** recorded for both systems (local vs. API-based inference may
  affect latency comparisons materially).

## Metrics

| Metric | Why it matters | Calculation | Direction | Acceptance threshold |
|---|---|---|---|---|
| Macro F1 | Equal weight per class; matches the real decision (missing a REFUTES is as costly as missing a SUPPORTS) | `sklearn.metrics.f1_score(average="macro")` over SUPPORTS/REFUTES/NOT_ENOUGH_INFO | Higher is better | Within 0.05 of specialist's corrected 0.3636 (clean n=27 sample, not the superseded 0.616) |
| REFUTES recall | On the clean sample the specialist detected 0 of 8 REFUTES claims correctly — a complete blind spot, not a partial one | `recall_score(labels=["REFUTES"])` | Higher is better | Meaningfully above 0.00 counts as an improvement; the specialist's clean-sample baseline is 0.00 |
| Accuracy | Secondary, easier to communicate to non-technical stakeholders | Standard accuracy | Higher is better | Reported, not gating |
| Evidence quality | Whether retrieved evidence is actually relevant to the claim (RAG-specific; no equivalent for the specialist, which is given evidence directly) | Manual or LLM-judged relevance rating on a sample | Higher is better | Reported, not gating (no specialist baseline to compare against) |
| Latency | Retrieval adds a processing step; matters for production feasibility | Wall-clock time per query | Lower is better | Reported, not gating |
| Cost | API/inference cost per query, relevant for production feasibility | $ per 1000 queries | Lower is better | Reported, not gating |
| Reproducibility | Whether another contributor can rerun and get consistent results | Variance across repeated runs | Lower variance is better | Reported, not gating |

## Definition of "close enough"

Stated before the comparison is run: the general model + RAG approach is considered competitive
with the specialist baseline if it achieves macro F1 within 0.05 of 0.3636 (the corrected,
clean-sample result) **and** achieves REFUTES recall meaningfully above 0.00, since the
specialist's clean-sample REFUTES recall is a complete 0.00. Meeting the F1 threshold alone is not sufficient
if it comes from trading the specialist's blind spot for a different, equally costly one.

## Threats to validity

- The specialist's own test in this spike used a diluted, keyword-filtered sample (see
  `outputs/assumptions.md`); the real comparison should use a stricter or manually curated set,
  meaning the specialist's baseline numbers reflect the full available clean sample (n=27) already — the acceptance
  threshold above may need revisiting once that happens.
- Possible train/test contamination on the specialist side (CLIMATE-FEVER is both its fine-tuning
  source and, in this spike, its evaluation source) is not present on the general-model side,
  which could make the comparison unfair in the specialist's favor unless controlled for (e.g., by
  testing both systems on genuinely held-out energy-savings claims not in CLIMATE-FEVER at all).
- Retrieval quality depends heavily on corpus construction, which is out of scope for this spike
  and not yet built.

## Minimum viable benchmark

- ~20-30 manually curated (not keyword-filtered) energy-savings claim/evidence pairs.
- Specialist model run once, as in this spike.
- General model + a simple retrieval baseline (e.g., BM25 or basic embedding search over the same
  evidence corpus) run once.
- Compare macro F1 and REFUTES recall only; skip cost/latency/evidence-quality for the MVP.

## Stronger follow-up benchmark

- Larger, manually curated or expert-annotated energy-savings claim set (100+), explicitly
  checked for no overlap with the specialist's fine-tuning data.
- 3+ repeated runs per system for variance estimates.
- Full metric suite including evidence quality (human or LLM-judged), latency, and cost.
- Ablation on retrieval corpus quality/size to separate "general model capability" from "retrieval
  system quality" as sources of performance difference.

## Correction note

The acceptance threshold and baseline references in this document were corrected from macro F1
0.378 to 0.3636, matching the verified `outputs/results.json` output and a local reproduction of
the spike run. The REFUTES recall baseline (0.00) is unchanged.
