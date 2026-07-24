"""
Energy-savings verification spike.

Tests Candidate A (amandakonet/climatebert-fact-checking) on a small,
energy-related subset of CLIMATE-FEVER.

This is a research SPIKE, not a production benchmark: it proves the
method is workable on a small sample, per CHALLENGE.md scope boundaries.
It is NOT the synthetic `make smoke` demo — it uses the real candidate
model and real (filtered) data.

Usage:
    python -m pip install transformers datasets scikit-learn torch
    python src/spike.py --sample-size 60 --seed 0

Requires internet access to the Hugging Face Hub at run time.
"""

from __future__ import annotations

import argparse
import json
import time
from dataclasses import asdict, dataclass
from pathlib import Path

# STRICT, multi-word energy-savings-specific phrases. Earlier version used
# single ambiguous words ("emissions", "carbon", "solar") which pulled in
# many general climate-science claims not actually about energy savings
# (see outputs/assumptions.md, unknown #4). This version requires a
# multi-word phrase that is specifically about energy use, efficiency, or
# savings, to raise on-topic sample purity.
STRICT_PHRASES = [
    "energy saving",
    "energy savings",
    "energy efficient",
    "energy efficiency",
    "save energy",
    "reduce energy",
    "energy consumption",
    "energy use",
    "renewable energy",
    "solar panel",
    "solar power",
    "solar energy",
    "wind power",
    "wind turbine",
    "wind energy",
    "energy payback",
    "kwh",
    "kilowatt",
    "energy star",
    "net zero energy",
    "energy bill",
    "energy cost",
    "electricity consumption",
    "electricity use",
    "energy production",
    "clean energy",
    "energy source",
]

MODEL_ID = "amandakonet/climatebert-fact-checking"

# NOTE: label maps are now built dynamically at run time (see
# build_gold_label_map / build_model_label_map below) from the actual
# dataset feature metadata and actual model config, instead of hardcoded
# guesses. The old hardcoded LABEL_MAP used string keys that never matched
# (gold labels are ints in climate_fever; model output labels use different
# strings than guessed), which silently collapsed every example into
# NOT_ENOUGH_INFO for both gold and prediction and produced a fake
# accuracy = 1.0. The run_model() sanity check below is here specifically
# to catch that failure mode if it recurs.
OUR_LABELS = ["SUPPORTS", "REFUTES", "NOT_ENOUGH_INFO"]


@dataclass
class Prediction:
    claim: str
    evidence: str
    gold_label: str
    predicted_label: str
    correct: bool


def load_energy_subset(sample_size: int, seed: int):
    """Load CLIMATE-FEVER and filter to an energy-related subset.

    Returns (filtered_rows, gold_label_map) where gold_label_map converts
    the dataset's raw claim_label (an int, e.g. 0/1/2/3) to our string
    schema, built from the dataset's own feature metadata rather than a
    hardcoded guess.
    """
    from datasets import load_dataset

    ds = load_dataset("climate_fever", split="test")

    # Build the gold label map from the dataset's own ClassLabel feature.
    # climate_fever's claim_label feature names are typically:
    # ["SUPPORTS", "REFUTES", "NOT_ENOUGH_INFO", "DISPUTED"] in that int order,
    # but we read it from the dataset itself instead of assuming the order.
    raw_names = ds.features["claim_label"].names
    print(f"[diagnostic] dataset claim_label int->name order: {list(enumerate(raw_names))}")

    gold_label_map = {}
    for i, name in enumerate(raw_names):
        name_upper = name.upper()
        if name_upper in ("SUPPORTS", "REFUTES", "NOT_ENOUGH_INFO"):
            gold_label_map[i] = name_upper
        else:
            # e.g. DISPUTED has no place in our 3-way schema -> fold into NEI
            gold_label_map[i] = "NOT_ENOUGH_INFO"

    ds = ds.shuffle(seed=seed)

    # Scan the FULL split (not stopping early) so we know the true count of
    # on-topic matches before sampling, rather than risking undersampling if
    # matches are sparse near the start of the shuffled order.
    all_matches = []
    for row in ds:
        claim_lower = row["claim"].lower()
        if any(phrase in claim_lower for phrase in STRICT_PHRASES):
            all_matches.append(row)

    print(
        f"[diagnostic] {len(all_matches)} claims matched the strict energy-savings "
        f"phrase filter out of {len(ds)} total in the test split."
    )

    if not all_matches:
        raise RuntimeError(
            "No energy-related examples found with the current phrase filter. "
            "Widen STRICT_PHRASES or check the dataset loaded correctly."
        )

    filtered = all_matches[:sample_size]
    if len(filtered) < sample_size:
        print(
            f"[diagnostic] WARNING: requested sample_size={sample_size} but only "
            f"{len(filtered)} on-topic matches exist. Using all available matches."
        )
    return filtered, gold_label_map


def run_model(examples, gold_label_map: dict) -> list[Prediction]:
    """Run Candidate A on each (claim, evidence) pair.

    IMPORTANT: this uses the model's tokenizer sentence-pair API directly
    (tokenizer(claim, evidence, ...)), matching the exact usage pattern
    documented on the model card
    (https://huggingface.co/amandakonet/climatebert-fact-checking, checked
    2026-07-20):

        features = tokenizer([claim], [evidence], padding='max_length',
                              truncation=True, return_tensors="pt",
                              max_length=512)

    An earlier version of this script instead concatenated claim and
    evidence into a single string with a literal "</s></s>" substring and
    passed that to a `text-classification` pipeline. That does NOT
    reliably reproduce the same token structure the model was fine-tuned
    on (the pipeline separately wraps the whole string in its own
    <s>...</s>, and literal "</s></s>" text is not guaranteed to be
    parsed as real special-token IDs). This was flagged as an open
    question during error analysis and is corrected here rather than left
    unresolved, since it could materially affect the REFUTES-recall
    finding — see docs/candidate_test_record.md for the before/after
    comparison.
    """
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_ID)
    model.eval()

    id2label = model.config.id2label
    print(f"[diagnostic] model id2label (uninformative defaults): {id2label}")

    NLI_TO_OURS = {
        "entailment": "SUPPORTS",
        "contradiction": "REFUTES",
        "neutral": "NOT_ENOUGH_INFO",
    }
    index_order = ["entailment", "contradiction", "neutral"]  # model card's documented order
    model_label_map = {}
    for raw_label in id2label.values():
        idx = int(raw_label.split("_")[-1])
        model_label_map[raw_label] = NLI_TO_OURS[index_order[idx]]
    print(f"[diagnostic] resolved model label map: {model_label_map}")

    predictions = []
    for row in examples:
        claim = row["claim"]
        # Use ALL available evidence sentences, not an arbitrary first-2 cap
        # (the earlier [:2] cap risked hiding the actual contradicting
        # sentence if it appeared later in the evidence list — a real
        # confound, not just a style choice). The tokenizer's own
        # max_length=512 truncation handles any overflow.
        evidence_texts = [e["evidence"] for e in row.get("evidences", [])]
        evidence = " ".join(evidence_texts) if evidence_texts else ""

        gold_label = gold_label_map.get(row.get("claim_label"), "NOT_ENOUGH_INFO")

        features = tokenizer(
            [claim],
            [evidence],
            padding="max_length",
            truncation=True,
            return_tensors="pt",
            max_length=512,
        )
        with torch.no_grad():
            logits = model(**features).logits
        predicted_idx = int(torch.argmax(logits, dim=1).item())
        raw_label = id2label[predicted_idx]
        predicted_label = model_label_map.get(raw_label, "NOT_ENOUGH_INFO")

        predictions.append(
            Prediction(
                claim=claim,
                evidence=evidence,
                gold_label=gold_label,
                predicted_label=predicted_label,
                correct=(gold_label == predicted_label),
            )
        )

    # Sanity check: if either gold or predicted labels collapsed to a single
    # class across the whole sample, something is almost certainly still
    # broken (this is exactly the bug that produced the earlier fake
    # accuracy = 1.0 result) — fail loudly instead of writing a misleading
    # result file.
    gold_classes = {p.gold_label for p in predictions}
    pred_classes = {p.predicted_label for p in predictions}
    if len(gold_classes) <= 1:
        raise RuntimeError(
            f"All gold labels collapsed to a single class {gold_classes}. "
            "The gold label mapping is almost certainly still wrong — "
            "check the [diagnostic] claim_label print above."
        )
    if len(pred_classes) <= 1:
        raise RuntimeError(
            f"All predicted labels collapsed to a single class {pred_classes}. "
            "The model label mapping is almost certainly still wrong — "
            "check the [diagnostic] id2label print above."
        )

    return predictions


def score(predictions: list[Prediction]) -> dict:
    from sklearn.metrics import accuracy_score, f1_score, recall_score

    gold = [p.gold_label for p in predictions]
    pred = [p.predicted_label for p in predictions]
    labels = OUR_LABELS

    return {
        "macro_f1": f1_score(gold, pred, labels=labels, average="macro", zero_division=0),
        "accuracy": accuracy_score(gold, pred),
        "nei_recall": recall_score(
            gold, pred, labels=["NOT_ENOUGH_INFO"], average="macro", zero_division=0
        ),
        "n": len(predictions),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample-size", type=int, default=60)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--output", type=str, default="outputs/results.json")
    args = parser.parse_args()

    start = time.time()
    errors = []

    try:
        examples, gold_label_map = load_energy_subset(args.sample_size, args.seed)
        predictions = run_model(examples, gold_label_map)
        metrics = score(predictions)
    except Exception as exc:  # noqa: BLE001 - spike script, capture and record any failure
        errors.append(str(exc))
        predictions = []
        metrics = {}

    runtime_s = time.time() - start

    output = {
        "model": MODEL_ID,
        "dataset": "climate_fever (test split, strict energy-savings phrase filtered)",
        "sample_size_requested": args.sample_size,
        "sample_size_actual": len(predictions),
        "seed": args.seed,
        "metrics": metrics,
        "runtime_seconds": round(runtime_s, 2),
        "errors": errors,
        "predictions": [asdict(p) for p in predictions],
    }

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(output, indent=2))

    print(f"Wrote {len(predictions)} predictions and metrics to {out_path}")
    if errors:
        print(f"Completed with errors: {errors}")
    else:
        print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
