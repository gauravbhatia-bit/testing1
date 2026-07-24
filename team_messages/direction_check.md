Subject: Direction check — energy-savings claim verification

**Selected use case:** Energy-savings claim verification. Given a stated energy-savings claim and
a supporting evidence passage, classify the relationship as SUPPORTS, REFUTES, or
NOT_ENOUGH_INFO. This supports an auditor/reviewer decision — e.g. in green-credit review or ESG
disclosure checking — on whether a claim is backed by evidence.

**Selected model and dataset:** `amandakonet/climatebert-fact-checking` (ClimateBERT fine-tuned
on CLIMATE-FEVER, MIT licensed), tested on a keyword-filtered energy-related subset of
CLIMATE-FEVER (test split). No public model is fine-tuned specifically on energy-savings claims —
this is the closest available specialist proxy, using a broader "climate claim verification"
model. Two other candidates were considered and rejected: a claim-*detection* model (wrong task —
detects whether something is a claim, not whether it's supported) and a general zero-shot NLI
model (not a specialist — reserved instead for the "general model" side of the future
specialist-vs-RAG comparison). Full comparison in `outputs/research_matrix.md`.

**Proposed test and metric:** Macro F1 as primary metric (equal weight per class — missing a
REFUTES matters as much as missing a SUPPORTS for an audit tool), accuracy and per-class recall as
secondary. Ran on n=40.

**Key assumption:** that climate-claim verification, broadly, is a defensible proxy for
energy-savings-claim verification specifically, given no closer public specialist exists.

**Main risk:** two things surfaced during testing that affect confidence in this direction:
1. The model shows a systematic blind spot — REFUTES recall is only 0.30, meaning it defaults to
   "not enough info" on 6 of 10 genuinely refuted claims. This is the costliest failure mode for
   an auditing use case specifically.
2. The keyword-based filter used to build the energy-related test sample pulled in a lot of
   general climate-science claims alongside genuinely energy-specific ones — the truly on-topic
   subset is closer to 8-10 of the 40 examples, not the full sample.

**Decision I'd like confirmed:** given the domain-proxy gap (climate-general vs.
energy-specific), is a "climate claim verification" specialist an acceptable stand-in for this
exercise, or should I look harder for a narrower-but-possibly-inaccessible energy-specific
alternative before finalizing? This doesn't block the rest of my work — I can proceed with the
current candidate while awaiting input, since it already meets the challenge's feasibility bar
(public, reproducible, low-cost).
