#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""synthesize.py — 把一条（合成）基因记录变成一条 v0.3 语用话语。

这是「投喂」的语法层：不是把字段原样塞进模型，而是先让记录说话——
谁、在什么时候、为了什么、凭什么、对谁、说了什么。
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
GRAMMAR = os.path.join(ROOT, "..", "grammar", "v0.3")
SCHEMA_PATH = os.path.join(GRAMMAR, "schemas", "bioir_utterance.v0.3.schema.json")
CHECKER_PATH = os.path.join(GRAMMAR, "tools", "utterance_check.py")

AS_OF = "2026-12-24T00:00:00Z"
OBS = "2026-12-20T09:00:00Z"
EVENT = "2026-12-20T09:00:00Z"
VALID_FROM = "2026-12-20T00:00:00Z"
CREATED = "2026-12-20T09:00:00Z"


def _load_checker():
    spec = importlib.util.spec_from_file_location("utterance_check", CHECKER_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _sha(obj):
    blob = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def make_utterance(rec, idx):
    """返回 (utterance, register)。"""
    purpose = rec["purpose"]
    base = {
        "irVersion": "0.3.0",
        "utterance_id": "urn:bioir:u:syn-%s-%04d" % (purpose, idx),
        "register": None,
        "illocution": "assert",
        "subject": {
            "namespace": "ncbi_gene",
            "provider_id": rec["gene_id"],
            "taxon_id": rec["taxon_id"],
            "symbol": rec["symbol"],
            "family": rec["family"],
        },
        "tense": {"as_of": AS_OF, "observation_time": OBS, "event_time": EVENT,
                  "valid_from": VALID_FROM, "valid_to": None},
        "deixis": {"speaker": "synthesizer", "project": "bioir-training",
                   "community": "synthetic"},
        "repair": {"supersedes": None, "reason": "synthetic fixture", "status": "open"},
        "polarity": "affirm", "quantifier": "existential", "epistemic_state": "known",
        "provenance": {"sources": ["synthetic fixture %s" % rec["gene_id"]],
                       "sha256": _sha(rec), "created_at": CREATED, "license": "CC0"},
    }

    if purpose == "notebook":
        base["register"] = "lab_notebook"
        base["predicate"] = {
            "text": "Observed expression of %s (%s) in %s; measured %s; run 2026-12-20."
                    % (rec["symbol"], rec["family"], rec["taxon"], rec["assay"]),
            "scope": "single synthetic record",
        }
        base["evidential"] = {"source": "instrumental", "access": "measured",
                              "level": "executed", "independence": "same_lab",
                              "supports": "component", "sources": ["synthetic assay run"],
                              "synthetic": True}
        base["commitment"] = {"strength": 0.4, "basis": "judgment", "stake": "none"}
        base["audience"] = ["human"]

    elif purpose == "claim":
        base["register"] = "claim"
        base["predicate"] = {
            "text": "We assert that %s (%s) is involved in %s, based on %s."
                    % (rec["symbol"], rec["family"], rec["function"], rec["assay"]),
            "scope": "synthetic claim",
        }
        base["evidential"] = {"source": "reported", "access": "read",
                              "level": "executed", "independence": "same_lab",
                              "supports": "claim", "sources": ["synthetic claim fixture"],
                              "synthetic": True}
        base["commitment"] = {"strength": 0.6, "basis": "judgment",
                              "stake": "synthetic claim"}
        base["audience"] = ["human", "machine"]

    elif purpose == "exchange":
        base["register"] = "exchange"
        base["predicate"] = {
            "text": "Manifest for %s (%s), lot %s, license CC0."
                    % (rec["gene_id"], rec["symbol"], rec["lot"]),
            "scope": "shipment lot",
        }
        base["evidential"] = {"source": "reported", "access": "read",
                              "level": "generated", "independence": "same_author",
                              "supports": "background", "sources": ["synthetic manifest"],
                              "synthetic": True}
        base["audience"] = ["machine"]

    elif purpose == "review":
        base["register"] = "review"
        base["predicate"] = {
            "text": "Review of %s: verdict inconclusive for %s."
                    % (rec["symbol"], rec["function"]),
            "scope": "synthetic review",
            "verdict": "inconclusive",
            "criteria": ["n=1", "no control arm"],
        }
        base["evidential"] = {"source": "quotative", "access": "read",
                              "level": "executed", "independence": "same_lab",
                              "supports": "claim", "sources": ["synthetic review"],
                              "synthetic": True}
        base["commitment"] = {"strength": 0.5, "basis": "judgment",
                              "stake": "review opinion"}
        base["audience"] = ["human"]

    elif purpose == "model_card":
        base["register"] = "model_card"
        base["illocution"] = "warn"
        base["predicate"] = {
            "text": "Model card for orthology model trained on %s." % rec["taxon"],
            "scope": "synthetic model",
            "training_scope": "%s synthetic records only" % rec["taxon"],
            "limitations": ["no real data", "no external validation"],
        }
        base["evidential"] = {"source": "inferential", "access": "computed",
                              "level": "machine_checked", "independence": "same_lab",
                              "supports": "background", "sources": ["synthetic model card"],
                              "synthetic": True}
        base["commitment"] = {"strength": 0.4, "basis": "judgment",
                              "stake": "model card"}
        base["audience"] = ["human", "machine"]

    else:
        raise ValueError("unknown purpose: %r" % purpose)

    return base, base["register"]


def validate(utterance, checker=None, schema=None):
    checker = checker or _load_checker()
    if schema is None:
        with open(SCHEMA_PATH, encoding="utf-8") as f:
            schema = json.load(f)
    return checker.Validator().validate(utterance, schema) + checker.semantic(utterance)


def main():
    import argparse
    ap = argparse.ArgumentParser(description="synthesize v0.3 utterances from synthetic records")
    ap.add_argument("--records", default=os.path.join(ROOT, "data", "synthetic_genes.jsonl"))
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "utterances.jsonl"))
    a = ap.parse_args()
    checker = _load_checker()
    with open(SCHEMA_PATH, encoding="utf-8") as f:
        schema = json.load(f)
    n = bad = 0
    with open(a.records, encoding="utf-8") as f, open(a.out, "w", encoding="utf-8") as g:
        for i, line in enumerate(f, 1):
            rec = json.loads(line)
            utt, reg = make_utterance(rec, i)
            errs = validate(utt, checker, schema)
            n += 1
            if errs:
                bad += 1
                print("[FAIL] %s %s: %s" % (rec["gene_id"], reg, errs[0]))
            g.write(json.dumps(utt, ensure_ascii=False) + "\n")
    print("synthesized %d utterances -> %s (invalid: %d)" % (n, a.out, bad))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
