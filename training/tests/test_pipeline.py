# -*- coding: utf-8 -*-
"""训练管线试点测试（零第三方依赖）。

运行：python -m unittest discover -s training/tests -v
"""
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "grammar", "v0.3", "tools"))

import license_gate
import synthesize
import build_dataset
import train_pilot

with open(os.path.join(ROOT, "data", "synthetic_genes.jsonl"), encoding="utf-8") as _f:
    RECORDS = [json.loads(x) for x in _f]


class TestLicenseGate(unittest.TestCase):
    def test_default_deny(self):
        sources = license_gate.load_sources()
        self.assertTrue(license_gate.check("synthetic", sources)[0])
        self.assertTrue(license_gate.check("ncbi_gene", sources)[0])
        self.assertFalse(license_gate.check("oma_orthologs", sources)[0])
        self.assertFalse(license_gate.check("tcga", sources)[0])
        self.assertFalse(license_gate.check("not_a_source", sources)[0])


class TestUtterances(unittest.TestCase):
    def test_every_record_makes_a_valid_utterance(self):
        checker = synthesize._load_checker()
        with open(synthesize.SCHEMA_PATH, encoding="utf-8") as f:
            schema = json.load(f)
        bad = []
        for i, rec in enumerate(RECORDS, 1):
            utt, reg = synthesize.make_utterance(rec, i)
            errs = synthesize.validate(utt, checker, schema)
            if errs:
                bad.append((rec["gene_id"], reg, errs[0]))
        self.assertEqual(bad, [], "invalid utterances: %s" % bad[:3])

    def test_registers_covered(self):
        regs = {synthesize.make_utterance(r, i)[1] for i, r in enumerate(RECORDS, 1)}
        self.assertEqual(regs, {"lab_notebook", "claim", "exchange", "review", "model_card"})


class TestDataset(unittest.TestCase):
    def test_split_and_no_gene_leakage(self):
        train, val, denied, invalid = build_dataset.build(RECORDS)
        self.assertEqual(invalid, [])
        self.assertEqual(denied, [])
        self.assertGreater(len(train), 0)
        self.assertGreater(len(val), 0)
        tr = {r["subject"]["provider_id"] for r in train}
        va = {r["subject"]["provider_id"] for r in val}
        self.assertEqual(tr & va, set(), "gene_id leaked across train/val")


class TestModel(unittest.TestCase):
    def test_pilot_accuracy(self):
        train, val, _, _ = build_dataset.build(RECORDS)
        model = train_pilot.train(train)
        metrics = train_pilot.evaluate(model, val)
        self.assertGreaterEqual(metrics["accuracy"], 0.8,
                                "pilot accuracy too low: %s" % metrics["accuracy"])
        self.assertEqual(set(metrics["per_class"]),
                         {"lab_notebook", "claim", "exchange", "review", "model_card"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
