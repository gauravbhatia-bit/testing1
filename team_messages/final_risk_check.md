Subject: Final risk check — energy-savings claim verification spike

**Current conclusion:** `amandakonet/climatebert-fact-checking` is a workable, publicly
accessible specialist candidate for a future comparison against a general model + RAG on
energy-savings claim verification — but it is not currently trustworthy for the specific use
case (auditing claims to catch unsupported ones). On a clean, strictly-filtered sample of all 27
genuinely on-topic claims available in CLIMATE-FEVER, the model detected zero of eight refuted
claims correctly (REFUTES recall = 0.00), defaulting to NOT_ENOUGH_INFO every time. Macro F1 on
this clean sample is 0.3636 and accuracy is 0.4444 (verified against `outputs/results.json` and
an independent local rerun of the spike script; an earlier draft of this document incorrectly
stated 0.378, corrected here). An earlier, broader test (n=40, since superseded) looked more
favorable (macro F1 0.616, REFUTES recall 0.30) but was diluted with general climate-science
claims not actually about energy savings — the corrected sample revealed the true severity.
Recommend: proceed with conditions (see `outputs/recommendation.md`), using this as the
specialist baseline for the future RAG comparison, but do not treat it as production-ready for
claim auditing as-is.

**Confidence:** Low (downgraded from an initial Medium once the sample-filtering issue was
found and corrected).

**Biggest limitation:** a complete blind spot on REFUTES — not a partial weakness. For an
auditing tool meant to catch false or unsupported energy-savings claims, a model that cannot
detect refutation at all is close to disqualifying on its own, even though it remains the best
publicly accessible candidate found. A secondary, smaller limitation: n=27 is the entire
available clean sample from this dataset (only 8 REFUTES examples), so this is a strong but
small-sample signal, not a large-scale guarantee.

**Unanswered question that could materially change the recommendation:** whether this total
REFUTES blind spot is specific to this model, or a general pattern in FEVER-style fine-tuned
verification models (which tend to have fewer REFUTES examples than NOT_ENOUGH_INFO during
training). If it's a general pattern, every future specialist candidate — and the general
model + RAG side of the eventual comparison — needs to be checked for the same failure mode as
a first-class design consideration, not treated as this model's individual flaw. Have not had
time to test a second specialist model to check whether this generalizes; flagging this as the
most useful next step if time allows before this ships to production use.

**Correction note:** macro F1 and accuracy were corrected from 0.378/0.481 to 0.3636/0.4444 after
verifying against the machine-readable `outputs/results.json` and a local reproduction of the
spike run. The REFUTES finding (0/8, recall 0.00) is unaffected by this correction.
