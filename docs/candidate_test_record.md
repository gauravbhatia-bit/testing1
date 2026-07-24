# Candidate Test Record — Candidate A

- **Use case and decision:** Supports an auditor/reviewer deciding whether a stated energy-savings
  claim is backed by the evidence provided (e.g., in a green-credit or ESG disclosure review).
- **Input:** A claim (short text) and one or more evidence passages.
- **Expected output:** One label — `SUPPORTS`, `REFUTES`, or `NOT_ENOUGH_INFO`.
- **Hypothesis:** A climate-domain fine-tuned verification model will noticeably outperform a
  generic zero-shot NLI model on this task, even though it was not fine-tuned on energy-savings
  claims specifically — demonstrating that domain-adjacent fine-tuning still carries real signal.
- **Model:** `amandakonet/climatebert-fact-checking` (fill in exact revision/commit hash at run
  time). Access: Hugging Face Hub, `transformers` pipeline. License: **MIT**. Fine-tuned
  ClimateBert on the textual entailment task using CLIMATE-FEVER data; predicts support
  (entailment), refute (contradiction), or not-enough-info (neutral) given claim-evidence pairs.
  Author reports 67% validation accuracy on their own held-out split — our measured 67.5%
  accuracy (n=40, energy-keyword-filtered) lines up closely with that published figure, though the
  samples are not identical.
- **Data:** CLIMATE-FEVER (loaded via `datasets.load_dataset("climate_fever")`, which resolves to
  the original `tdiggelm/climate_fever` hosting). License: **unspecified by the original
  authors** — the Hugging Face dataset card lists it as "unknown." A separately re-hosted copy
  (`mteb/climate-fever`) lists CC BY-SA 4.0, likely inherited by convention since the evidence
  sentences are drawn from English Wikipedia, but this is not confirmed by the original authors
  and should not be treated as authoritative. Provenance: 1,535 real-world climate claims
  collected from the internet, each with human-annotated evidence sentences from Wikipedia.
  Citation: Diggelmann et al., "CLIMATE-FEVER: A Dataset for Verification of Real-World Climate
  Claims" (2020), arXiv:2012.00614. Split: test split (only split available), filtered to an
  energy-related subset. Contamination risk: HIGH — dataset is also the model's fine-tuning
  source; flagged in `outputs/assumptions.md`.
- **Sample:** All 27 genuinely on-topic examples found by the strict multi-word energy-savings
  phrase filter (`STRICT_PHRASES` in `src/spike.py`), out of 1535 total in the CLIMATE-FEVER test
  split. This supersedes an earlier, broader keyword filter that produced n=40 but was diluted
  with general climate-science claims (see `outputs/assumptions.md`). Selection rule: exhaustive —
  every claim matching the strict phrase list was included, not a further sub-sample.
- **Objective:** Maximize macro F1 across the three labels.
- **Metrics:** Primary — macro F1. Secondary — accuracy, and per-class recall for
  `NOT_ENOUGH_INFO` specifically (since it is the class most likely to be under-predicted).
- **Controls:** Fixed model revision, greedy/deterministic decoding (no sampling), fixed prompt
  format if the model is prompted rather than run as a classifier head, single run recorded (no
  repeated-run averaging at spike scale — noted as a limitation, not a design choice).
- **Result:**

  **Superseded result (n=40, broad keyword filter — kept for record, see limitation below):**
  macro F1 0.616, accuracy 0.675. This sample was later found to be diluted with general
  climate-science claims not actually about energy savings.

  **Corrected result (n=27, strict multi-word energy-savings phrase filter, seed=0):** this is
  the authoritative result, recomputed and verified directly from `outputs/results.json` (both
  the file's own recorded metrics and an independent local rerun of `src/spike.py` agree exactly).
  Only 27 genuinely on-topic claims exist in the entire CLIMATE-FEVER test split (1535 total) —
  the strict filter surfaced all of them, no further sampling needed.

  | Metric | Value |
  |---|---|
  | Macro F1 | 0.3636 |
  | Accuracy | 0.4444 |
  | NOT_ENOUGH_INFO recall | 0.818 |

  Confusion matrix (gold rows x predicted columns), verified directly against the raw predictions
  in `outputs/results.json`:

  | Gold \ Predicted | SUPPORTS | REFUTES | NOT_ENOUGH_INFO | Recall |
  |---|---|---|---|---|
  | SUPPORTS (n=8) | 3 | 0 | 5 | 0.375 |
  | REFUTES (n=8) | 0 | 0 | 8 | **0.000** |
  | NOT_ENOUGH_INFO (n=11) | 0 | 2 | 9 | 0.818 |

  **Key finding (strengthened from the earlier diluted test):** on genuinely energy-specific
  claims, the model detected **zero of eight** refuted claims correctly — it defaulted to
  NOT_ENOUGH_INFO on every single REFUTES example. This is not a partial weakness, it is a total
  failure on the single class most relevant to catching false or unsupported energy-savings
  claims. The earlier n=40 result (30% REFUTES recall) understated this because it was diluted
  with general climate claims where the model performs somewhat better. The corrected, purer
  sample makes clear that this candidate cannot currently be trusted to flag refuted
  energy-savings claims at all.

  A caveat in the other direction: n=8 REFUTES examples is a very small denominator — zero
  successes out of 8 is a strong signal but not a large-sample guarantee of exactly 0% true
  recall. Still, combined with the same directional finding at n=40 (weaker but same pattern),
  this is a consistent, not a one-off, result.

- **Limitations:** Small sample size; domain proxy (climate, not energy-specific); possible
  train/test contamination; single run, no variance estimate; not evidence of production-grade
  performance — proves only that the method is workable, per CHALLENGE.md scope.

- **Correction note:** an earlier draft of this record reported macro F1 0.378, accuracy 0.481,
  and a SUPPORTS row of 4/0/4 (recall 0.500). These were transcription errors from a manual
  recount that did not match the script's actual output. The corrected figures above were
  verified two ways: (1) reading `outputs/results.json`'s own `metrics` field directly, and
  (2) an independent local rerun of `src/spike.py --sample-size 60 --seed 0`, which reproduced
  the same result end-to-end. The REFUTES row (0/8 correct) and NOT_ENOUGH_INFO row were unaffected
  and remain unchanged.
