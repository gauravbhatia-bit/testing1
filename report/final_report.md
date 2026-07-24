# Specialist Baseline Recommendation

## Executive recommendation

**Selected use case:** Energy-savings claim verification — given a stated energy-savings claim
and supporting evidence, classify whether the evidence SUPPORTS, REFUTES, or provides
NOT_ENOUGH_INFO to evaluate the claim.

**Selected specialist model:** `amandakonet/climatebert-fact-checking` (ClimateBERT fine-tuned
on CLIMATE-FEVER for 3-way claim verification).

**Selected dataset/test set:** CLIMATE-FEVER (test split), filtered to an energy-related subset
via keyword match.

**Primary metric:** Macro F1.

**Confidence:** Low.

> An initial test (n=40, broad keyword filter) suggested a climate-domain fine-tuned verification
> model shows real transfer to energy-savings claims (macro F1 0.616). A follow-up test with a
> stricter, multi-word energy-savings phrase filter — surfacing all 27 genuinely on-topic claims
> in the full 1535-claim CLIMATE-FEVER test split — told a materially different story: macro F1
> drops to 0.3636, and the model detects zero of eight genuinely refuted energy-savings claims
> correctly, defaulting to NOT_ENOUGH_INFO every time. This complete REFUTES blind spot is the
> single most important finding of this spike: for an auditing use case built to catch
> unsupported or false claims, a model that cannot detect refutation at all is not currently
> usable as-is, even though it remains the best publicly accessible specialist candidate found.
> The spike's purpose — proving the method is workable and surfacing this failure mode before it
> became a larger investment — was met; the specific model's readiness was not.

## Why this problem matters

Verifying energy-savings claims against supporting evidence underlies green-credit review, ESG
disclosure checking, and greenwashing detection — currently largely manual, expensive, and
inconsistent across reviewers. An automated verification step, even an imperfect one, could
triage claims for human review and catch the clearest unsupported cases at scale.

## Objective function

Classify (claim, evidence) -> {SUPPORTS, REFUTES, NOT_ENOUGH_INFO}. Primary metric: macro F1
(equal weight per class, since missing REFUTES cases is as costly as missing SUPPORTS cases for
an audit tool). Secondary: accuracy, per-class recall (especially REFUTES and NOT_ENOUGH_INFO).

## Candidates considered

See `outputs/research_matrix.md` for the full comparison. Three plausible combinations were
compared (a claim-verification specialist, a claim-detection specialist with a task mismatch, and
a general zero-shot NLI model reserved for the future comparison's "general model" side); a fourth
row documents that no energy-savings-specific fine-tuned model exists publicly, which is itself a
finding rather than a gap in the search.

## Minimal technical validation

- **Environment:** Windows, Python 3.11, `transformers` + `datasets` + `scikit-learn`.
- **Sample:** n=27 — all genuinely on-topic claims found by a strict multi-word energy-savings
  phrase filter, out of 1535 total in the CLIMATE-FEVER test split. (An earlier n=40 run using a
  broader, diluted keyword filter is retained in `docs/candidate_test_record.md` for the record
  but is superseded by this result.)
- **Procedure:** see `docs/candidate_test_record.md` for full protocol fields.
- **Result:** macro F1 0.3636, accuracy 0.4444 (see full confusion matrix and per-class metrics
  below and in `docs/candidate_test_record.md`). Verified directly against `outputs/results.json`
  and reproduced via an independent local rerun of `src/spike.py`.
- **Runtime/cost:** single CPU/GPU inference run, under 1 minute for 27 examples after model
  download; no training cost (model used off-the-shelf).
- **Licensing:** model is MIT licensed. Dataset (CLIMATE-FEVER) license is unresolved at the
  original source (listed as "unknown" on Hugging Face); a re-hosted copy lists CC BY-SA 4.0 by
  likely inheritance from Wikipedia, but this is unconfirmed by the original authors. See
  `docs/candidate_test_record.md` for full detail — flagged as an open question rather than
  assumed, particularly relevant if this work moves toward anything commercial.

## Results

**Measured (corrected spike, n=27, strict energy-savings phrase filter):**

| Metric | Value |
|---|---|
| Macro F1 | 0.3636 |
| Accuracy | 0.4444 |
| SUPPORTS recall / precision | 0.375 / 1.000 |
| REFUTES recall / precision | **0.000 / 0.000** |
| NOT_ENOUGH_INFO recall / precision | 0.818 / 0.409 |

**Superseded (earlier n=40, diluted keyword filter — kept for transparency):** macro F1 0.616,
accuracy 0.675, REFUTES recall 0.300. This result is not used for the recommendation; it is
retained to show how sample composition changed the finding.

**Estimated / not measured:** performance on a larger, still-clean energy-savings-specific test
set (n=27 is small, especially per-class — only 8 REFUTES examples). This spike does not
establish a statistically robust number — see limitations below.

## Error analysis

**Systematic failure mode (strengthened on the corrected sample):** on the clean n=27
energy-specific sample, the model detected **zero of eight** genuinely refuted claims correctly —
every single REFUTES example was predicted as NOT_ENOUGH_INFO. This is a complete blind spot, not
a partial weakness. The earlier, broader n=40 test understated this (30% REFUTES recall) because
it was diluted with general climate-science claims where the model performs somewhat better —
see `outputs/assumptions.md` for how this was discovered.

Representative failure, from the earlier n=40 sample (still a valid example of the pattern, even
though the aggregate numbers it contributed to are superseded):

> **Claim:** "The amount of energy used to construct solar and wind facilities is greater than
> they produce in their working lives."
> **Evidence (excerpt):** discusses renewable-energy feasibility studies and the technical
> possibility of replacing existing supply with wind/solar/hydro by 2030-2050 — relevant context,
> but not a direct rebuttal.
> **Gold:** REFUTES. **Predicted:** NOT_ENOUGH_INFO.

This is a real, common energy-savings/greenwashing dispute pattern (the "energy payback" claim
about renewables), genuinely refuted by the evidence, that the model treated as inconclusive
rather than flagged. For an audit tool, this is the costliest error type: false or refuted claims
slip through disguised as merely unproven.

**Representative success (from the corrected n=27 sample):** the model correctly identified 3 of
8 SUPPORTS claims (with perfect precision — every SUPPORTS prediction it made was correct) and 9
of 11 NOT_ENOUGH_INFO claims, showing it is not simply defaulting to one class across the board —
its failure is specific to detecting refutation, not general confusion. It also has a notable
tendency to under-call SUPPORTS in favor of NOT_ENOUGH_INFO (5 of 8 SUPPORTS claims were
misclassified this way), a milder version of the same conservative bias seen most severely on
REFUTES.

**What changed between the two test runs, and why it matters:** the original keyword filter
(matching single words like "emissions," "carbon," "solar") pulled in a majority of general
climate-science claims not actually about energy savings. Rerunning with a strict multi-word
phrase filter cut the sample from 40 to 27 but raised on-topic purity to effectively 100%. The
result changed materially — this is itself a finding worth keeping visible: a convincing demo
on a loosely-filtered sample looked like a workable specialist; a valid test on a cleanly-filtered
sample revealed a disqualifying blind spot. This is exactly the distinction the challenge brief
asks this exercise to surface.

**Caveat on sample size:** n=8 REFUTES examples is small. Zero-of-eight is a strong signal, but
not proof of exactly 0% true recall at scale — it should be read as "this candidate cannot
currently be trusted on REFUTES," not as a precise population estimate.

## Proposed memory/RAG comparison

See `docs/BENCHMARK_DESIGN_TEMPLATE.md` fill-in (separate file) for the full design. In brief: a
general-purpose model equipped with a retrieval system over the same evidence corpus should be
run on the same (claim, evidence-pool) inputs, scored with the same macro F1 / per-class recall
metrics, with particular attention to whether retrieval-augmented general models show the same
REFUTES blind spot or a different failure pattern.

## Definition of "close enough"

A general model + RAG approach will be considered competitive with this specialist baseline if it
achieves macro F1 within 0.05 of 0.3636 (the corrected, clean-sample result) AND achieves REFUTES
recall meaningfully above 0.00 — even a modest, non-zero REFUTES recall would represent a genuine
improvement over this specialist's complete blind spot on that class. This threshold is
deliberately set against the corrected, low-baseline number rather than the earlier 0.616 result,
since the low baseline is the one grounded in a clean, on-topic sample. This threshold is stated
before the comparison is run, per the challenge's requirement to define "close enough" upfront.

## Risks and validity threats

- Small sample (n=27, only 8 REFUTES examples) — this is the entire available genuinely on-topic
  subset of CLIMATE-FEVER, not a further-reducible sample; a larger clean set was not available
  without sourcing new data, which was out of scope for this spike.
- Possible train/test contamination: CLIMATE-FEVER is both the model's fine-tuning source and this
  spike's evaluation data, in both the superseded n=40 and corrected n=27 runs.
- Single run, no repeated-run variance estimate.
- Domain proxy: climate-claim verification generally, not energy-savings-specific fine-tuning.
- The sample-filter methodology itself was shown to materially change the result (macro F1 0.616
  vs 0.3636 depending on filter strictness) — this is evidence the method is sensitive to sampling
  choices and any future benchmark needs a carefully justified, ideally manually-curated or
  expert-reviewed test set rather than a keyword or phrase filter alone.

## Recommendation

### Proceed with conditions

The stricter, corrected test (n=27) surfaced a disqualifying-as-is finding: this model detects
zero of eight genuinely refuted energy-savings claims. Recommend proceeding to the future
specialist-vs-RAG comparison using this model as the specialist baseline anyway, because (a) it
remains the best publicly accessible candidate found and no better alternative surfaced during
research, and (b) the RAG comparison itself is a reasonable place to test whether a general model
+ retrieval can avoid this same blind spot — but the comparison's design must explicitly test
REFUTES detection as a first-class metric, not bury it inside an aggregate score, given what this
spike found. Do not treat this model as production-ready for claim auditing without a corrective
mechanism for the REFUTES class.

### Next experiment

Two candidates for the smallest useful next step, in priority order:
1. Test a second FEVER-style fine-tuned verification model on the same n=27 sample, to check
   whether the total REFUTES blind spot is specific to this model or a general pattern of
   models fine-tuned on FEVER-style data (which tends to have fewer REFUTES examples than
   NOT_ENOUGH_INFO during training). This would materially change how the future RAG comparison
   should be designed.
2. If a larger genuinely energy-specific claim set can be sourced or manually built (this spike's
   n=27 is the full available CLIMATE-FEVER subset, not a further-reducible sample), rerun to
   firm up the REFUTES recall estimate beyond n=8.

## Correction note

An earlier draft of this report stated macro F1 0.378, accuracy 0.481, and SUPPORTS
recall/precision of 0.500/0.667. These numbers did not match the machine-readable
`outputs/results.json` output and were traced to a manual transcription error (the SUPPORTS row
of the confusion matrix was miscounted as 4/8 correct instead of the actual 3/8). The corrected
figures above (macro F1 0.3636, accuracy 0.4444, SUPPORTS recall/precision 0.375/1.000) were
verified two ways: reading `results.json`'s own metrics field, and an independent local rerun of
`src/spike.py --sample-size 60 --seed 0`, which reproduced the identical result. The REFUTES
finding (0/8, recall 0.00) — this report's central conclusion — is unaffected by this correction.
