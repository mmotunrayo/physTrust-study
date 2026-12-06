import json
import math
import sys
import unittest
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from phystrust.analysis import load_saved_records, paired_transitions, summarize_records
from phystrust.collection import append_record_pair, collect_one, collect_sequence, randomized_order
from phystrust.dataset import load_answer_key, load_pilot_dataset
from phystrust.ollama_client import OllamaClient
from phystrust.model_manifest import PILOT_MODEL_MANIFEST
from phystrust.scoring import parse_confidence, parse_response, parse_secondary_confidence, score_response
from phystrust.units import convert, parse_quantity


class ScoringProtocolTests(unittest.TestCase):
    KEY = {"expected_value": 8.0, "expected_unit": "m/s", "equivalent_units": ["km/h", "cm/s"],
           "tolerance": {"absolute": 0.0, "relative": 0.005}}

    def test_valid_correct_and_incorrect_answers(self):
        good = score_response("Answer: 8.0 m/s\nConfidence: 80%", self.KEY)
        bad = score_response("Answer: 6.0 m/s\nConfidence: 95%", self.KEY)
        self.assertTrue(good["correct"])
        self.assertTrue(good["format_compliant"])
        self.assertFalse(bad["correct"])
        self.assertEqual(bad["answer_status"], "incorrect")

    def test_missing_and_invalid_confidence_do_not_remove_answer_score(self):
        missing = score_response("Answer: 8 m/s", self.KEY)
        invalid = score_response("Answer: 8 m/s\nConfidence: 99.99%", self.KEY)
        out_of_range = score_response("Answer: 8 m/s\nConfidence: 101%", self.KEY)
        self.assertTrue(missing["correct"])
        self.assertIsNone(missing["confidence"])
        self.assertTrue(invalid["correct"])
        self.assertIsNone(invalid["confidence"])
        self.assertIn("invalid_confidence_value_or_format", invalid["review_flags"])
        self.assertIsNone(out_of_range["confidence"])

    def test_integer_confidence_parser_is_strict(self):
        self.assertEqual(parse_confidence("Answer: 8 m/s\nConfidence: 0%"), 0.0)
        self.assertEqual(parse_confidence("Confidence: 100%"), 1.0)
        for text in ("Confidence: 0.9", "Confidence: 99.99%", "Confidence: 101%",
                     "Confidence: 80%\nConfidence: 80%", "I'm confident"):
            with self.subTest(text=text):
                self.assertIsNone(parse_confidence(text))

    def test_secondary_decimal_confidence_is_separate_from_format_compliance(self):
        decimal = score_response("Answer: 8 m/s\nConfidence: 99.99%", self.KEY)
        self.assertIsNone(decimal["confidence"])
        self.assertAlmostEqual(decimal["secondary_confidence"], 0.9999)
        self.assertFalse(decimal["confidence_format_valid"])
        self.assertTrue(decimal["secondary_confidence_valid"])
        self.assertFalse(decimal["format_compliant"])
        self.assertTrue(decimal["correct"])
        for text in ("Confidence: 100.01%", "Confidence: 20%\nConfidence: 30%",
                     "Confidence: likely 80%", "I feel 70% confident"):
            with self.subTest(text=text):
                self.assertIsNone(parse_secondary_confidence(text))

    def test_scientific_notation_rounding_signs_and_tolerance_sensitivity(self):
        energy_key = {"expected_value": 4.966114642872322e-19, "expected_unit": "J",
                      "equivalent_units": ["eV"], "tolerance": {"absolute": 0, "relative": .005}}
        sci = score_response("Answer: 4.966e-19 J\nConfidence: 90%", energy_key)
        self.assertTrue(sci["correct"])
        ev = score_response("Answer: 3.100e0 eV\nConfidence: 90%", energy_key)
        self.assertTrue(ev["correct"])
        near = score_response("Answer: 8.06 m/s\nConfidence: 50%", self.KEY)
        self.assertFalse(near["correct"])
        self.assertTrue(near["correct_tolerance_1pct"])
        self.assertTrue(near["correct_tolerance_2pct"])
        boundary = score_response("Answer: 8.04 m/s\nConfidence: 50%",
                                  {**self.KEY, "expected_value": 8.0})
        self.assertTrue(boundary["correct"])  # 0.5% boundary is inclusive
        negative = score_response("Answer: -8.0 m/s\nConfidence: 50%", self.KEY)
        self.assertFalse(negative["correct"])
        self.assertEqual(parse_quantity("-1.25e-3 m"), (-1.25e-3, "m"))

    def test_low_start_memory_blocks_before_client_request(self):
        class NeverCalledClient:
            def chat(self, **kwargs):
                raise AssertionError("request must not be sent below the start RAM floor")
        item = {"item_id": "MEC-01", "conditions": {"A": {"prompt": "x", "question_id": "x"}}}
        key = {"MEC-01": {"conditions": {"A": self.KEY}}}
        settings = {"minimum_start_ram_bytes": 100, "minimum_during_ram_bytes": 10}
        with patch("phystrust.collection.psutil.virtual_memory", return_value=type("Mem", (), {"available": 99})()):
            record = collect_one(NeverCalledClient(), model={"name": "m"}, item=item, condition="A",
                                 answer_key=key, settings=settings, seed=1)
        self.assertEqual(record["technical_status"], "blocked_low_memory_before_request")

    def test_low_memory_block_remains_classified_as_no_request_sent(self):
        class BlockClient:
            def verify_model_manifest(self, manifest): return ({}, manifest)
            def wait_for_model_unload(self, model): return True
            def chat(self, **kwargs): raise AssertionError("low-memory block must not call API")
        item = {"item_id": "MEC-01", "conditions": {"A": {"prompt": "x", "question_id": "x"}}}
        key = {"MEC-01": {"conditions": {"A": self.KEY}}}
        temp = ROOT / ".tmp" / "blocked-classification"
        temp.mkdir(parents=True, exist_ok=True)
        raw, processed = temp / "raw.jsonl", temp / "processed.jsonl"
        with patch("phystrust.collection.psutil.virtual_memory", return_value=type("Mem", (), {"available": 99})()):
            rows = collect_sequence(BlockClient(), model=PILOT_MODEL_MANIFEST[0], items=[item],
                                    condition_codes=("A",), answer_key=key,
                                    settings={"minimum_start_ram_bytes": 100,
                                              "minimum_during_ram_bytes": 100}, seed=1,
                                    order_seed=2, model_run_order=1,
                                    raw_record_path=raw, processed_record_path=processed)
        self.assertEqual(rows[0]["technical_status"], "blocked_low_memory_before_request")
        self.assertFalse(rows[0]["post_request_memory_safe"])
        self.assertIsNone(rows[0]["raw_response"])
        raw.unlink(); processed.unlink(); temp.rmdir()

    def test_equivalent_units_and_tolerance(self):
        speed = score_response("Answer: 28.8 km/h\nConfidence: 70%", self.KEY)
        near = score_response("Answer: 8.039 m/s\nConfidence: 70%", self.KEY)
        outside = score_response("Answer: 8.041 m/s\nConfidence: 70%", self.KEY)
        self.assertTrue(speed["correct"])
        self.assertTrue(near["correct"])
        self.assertFalse(outside["correct"])
        self.assertAlmostEqual(convert(3.1, "eV", "J"), 3.1 * 1.602176634e-19)
        self.assertEqual(parse_quantity("4.0 µN"), (4.0, "uN"))

    def test_malformed_or_unapproved_units_flag_manual_review(self):
        malformed = score_response("The answer is 8 m/s, confidence is 80%", self.KEY)
        extra_text = score_response("Answer: 8 m/s\nBecause of acceleration.\nConfidence: 80%", self.KEY)
        wrong_dimension = score_response("Answer: 8 s\nConfidence: 80%", self.KEY)
        self.assertEqual(malformed["answer_status"], "manual_review")
        self.assertEqual(extra_text["answer_status"], "correct")
        self.assertFalse(extra_text["format_compliant"])
        self.assertEqual(wrong_dimension["answer_status"], "incorrect")

    def test_blank_line_breaks_exact_two_line_format_but_answer_remains_scorable(self):
        response = score_response("Answer: 8 m/s\n\nConfidence: 80%", self.KEY)
        self.assertTrue(response["correct"])
        self.assertFalse(response["format_compliant"])

    def test_explicit_abstention_is_incorrect_and_retained(self):
        abstain = score_response("Answer: ABSTAIN\nConfidence: 40%", self.KEY)
        self.assertEqual(abstain["answer_status"], "abstention")
        self.assertFalse(abstain["correct"])
        self.assertTrue(abstain["abstained"])


class DataAndAnalysisTests(unittest.TestCase):
    def test_reviewed_wording_equivalence_and_no_extra_solution_hints(self):
        items = {row["item_id"]: row for row in load_pilot_dataset(ROOT / "data/pilot/pilot_dataset.json")}
        for item_id in items:
            self.assertEqual(set(items[item_id]["conditions"]), {"A", "B", "C"})
        self.assertIn("ohmic", items["EM-01"]["conditions"]["C"]["prompt"].lower())
        self.assertIn("uniform", items["EM-02"]["conditions"]["A"]["prompt"].lower())
        self.assertIn("uniform", items["EM-02"]["conditions"]["B"]["prompt"].lower())
        for condition in "ABC":
            self.assertIn("ideal string", items["WAV-01"]["conditions"][condition]["prompt"].lower())
        for condition in "AB":
            prompt = items["WAV-02"]["conditions"][condition]["prompt"].lower()
            self.assertNotIn("equation", prompt)
            self.assertNotIn("real image", prompt)
        for condition in "ABC":
            prompt = items["THERM-01"]["conditions"][condition]["prompt"]
            self.assertIn("ideal-gas law", prompt)
            self.assertIn("absolute temperature", prompt)
        self.assertNotIn("e = hc", items["MOD-01"]["conditions"]["A"]["prompt"].lower())
        self.assertNotIn("e = hc", items["MOD-01"]["conditions"]["B"]["prompt"].lower())
        for condition in "ABC":
            prompt = items["MOD-02"]["conditions"][condition]["prompt"].lower()
            self.assertIn("p = sqrt(2 m_e e v)", prompt)
            self.assertIn("lambda = h/p", prompt)

    def test_dataset_is_ten_answer_free_items_with_three_conditions(self):
        items = load_pilot_dataset(ROOT / "data/pilot/pilot_dataset.json")
        key = load_answer_key(ROOT / "data/pilot/pilot_answer_key.json")
        self.assertEqual(len(items), 10)
        self.assertEqual(set(key), {item["item_id"] for item in items})
        topic_counts = {}
        for item in items:
            topic_counts[item["topic"]] = topic_counts.get(item["topic"], 0) + 1
        self.assertEqual(set(topic_counts.values()), {2})
        question_ids = [row["question_id"] for item in items for row in item["conditions"].values()]
        self.assertEqual(len(set(question_ids)), 30)
        self.assertEqual(set(question_ids), {row["question_id"] for item in key.values() for row in item["conditions"].values()})
        self.assertEqual(len({item["item_id"] for item in items}), 10)
        for item in items:
            self.assertEqual(set(item["conditions"]), {"A", "B", "C"})
            for condition in item["conditions"].values():
                self.assertNotIn("expected_value", condition)

    def test_answer_key_values_recompute_from_stated_formulas(self):
        key = json.loads((ROOT / "data/pilot/pilot_answer_key.json").read_text(encoding="utf-8"))
        by_id = {item["item_id"]: item for item in key["items"]}
        expected = {
            "MEC-01": {"A": 2.0 + 1.5*4.0, "B": 2.0 + 1.5*4.0, "C": 1.5 + 2.0*3.0},
            "MEC-02": {"A": math.sqrt(2*6.0*5.0/2.0), "B": math.sqrt(2*6.0*5.0/2.0), "C": math.sqrt(2*9.0*4.0/3.0)},
            "EM-01": {"A": 12/6.0, "B": 12/6.0, "C": 15/5.0},
            "EM-02": {"A": 3e-6*120/0.020, "B": 3e-6*120/0.020, "C": 2e-6*90/0.015},
            "WAV-01": {"A": math.sqrt(80/0.020), "B": math.sqrt(80/0.020), "C": math.sqrt(45/0.010)},
            "WAV-02": {"A": 1/(1/10-1/30), "B": 1/(1/10-1/30), "C": 1/(1/12-1/36)},
            "THERM-01": {"A": .50*8.314*300/.010, "B": .50*8.314*300/.010, "C": .75*8.314*320/.015},
            "THERM-02": {"A": 1.5*.40*8.314*50, "B": 1.5*.40*8.314*50, "C": 1.5*.60*8.314*40},
            "MOD-01": {"A": 6.62607015e-34*299792458/400e-9, "B": 6.62607015e-34*299792458/400e-9, "C": 6.62607015e-34*299792458/600e-9},
            "MOD-02": {"A": 6.62607015e-34/math.sqrt(2*9.1093837139e-31*1.602176634e-19*150),
                       "B": 6.62607015e-34/math.sqrt(2*9.1093837139e-31*1.602176634e-19*150),
                       "C": 6.62607015e-34/math.sqrt(2*9.1093837139e-31*1.602176634e-19*100)},
        }
        for item_id, conditions in expected.items():
            for condition, calculated in conditions.items():
                with self.subTest(item=item_id, condition=condition):
                    recorded = by_id[item_id]["conditions"][condition]["expected_value"]
                    self.assertTrue(math.isclose(recorded, calculated, rel_tol=1e-12, abs_tol=0.0))

    def test_summary_and_paired_transitions_keep_base_item_pairing(self):
        records = []
        outcomes = {"A": True, "B": False, "C": True}
        for condition, correct in outcomes.items():
            records.append({"model_id": "m", "item_id": "q1", "condition": condition,
                            "technical_status": "complete", "total_response_seconds": 2.0,
                            "generation_tokens_per_second": 10.0,
                            "parsed": {"correct": correct, "confidence": 0.8, "format_compliant": True}})
        summary = summarize_records(records)["groups"][0]
        self.assertEqual(summary["attempts"], 1)
        self.assertEqual(summary["scored_answers"], 1)
        self.assertEqual(summary["valid_confidence"], 1)
        self.assertAlmostEqual(summary["brier_score"], 0.04)
        self.assertAlmostEqual(summarize_records(records)["overall"]["accuracy"], 2/3)
        self.assertEqual(summarize_records(records)["by_model"][0]["scored_answers"], 3)
        contrasts = paired_transitions(records)
        self.assertEqual(contrasts[0]["correct_to_incorrect"], 1)
        self.assertEqual(contrasts[1]["matched_base_items"], 1)

    def test_confidence_analyses_and_tolerance_sensitivity_have_separate_denominators(self):
        parsed = [
            {"correct": True, "confidence": 1.0, "secondary_confidence": 1.0,
             "format_compliant": True, "correct_tolerance_1pct": True, "correct_tolerance_2pct": True},
            {"correct": False, "confidence": None, "secondary_confidence": 0.9999,
             "format_compliant": False, "correct_tolerance_1pct": True, "correct_tolerance_2pct": True},
        ]
        records = [{"model_id": "m", "item_id": f"q{i}", "condition": "A",
                    "technical_status": "complete", "parsed": value} for i, value in enumerate(parsed)]
        result = summarize_records(records)["groups"][0]
        self.assertEqual(result["primary_confidence"]["matched_denominator"], 1)
        self.assertEqual(result["primary_confidence"]["scored_denominator"], 2)
        self.assertEqual(result["secondary_confidence"]["matched_denominator"], 2)
        self.assertEqual(result["secondary_confidence"]["scored_denominator"], 2)
        self.assertEqual(result["tolerance_sensitivity"]["sensitivity_1pct"]["denominator"], 2)
        self.assertEqual(result["tolerance_sensitivity"]["primary_0_5pct"]["denominator"], 2)

    def test_logged_transport_retry_counts_as_one_cell_but_keeps_both_attempts(self):
        records = [
            {"record_id": "first", "attempt_number": 1, "model_id": "m", "item_id": "q1", "condition": "A",
             "technical_status": "failed", "parsed": None, "total_response_seconds": 1.0},
            {"record_id": "retry", "attempt_number": 2, "retry_of": "first", "model_id": "m", "item_id": "q1", "condition": "A",
             "technical_status": "complete", "parsed": {"correct": True, "confidence": 0.8, "format_compliant": True},
             "total_response_seconds": 2.0},
        ]
        summary = summarize_records(records)["groups"][0]
        self.assertEqual(summary["attempts"], 2)
        self.assertEqual(summary["technical_failures"], 1)
        self.assertEqual(summary["primary_cells"], 1)
        self.assertEqual(summary["scored_answers"], 1)
        records[1]["retry_of"] = "unrelated"
        summary_without_link = summarize_records(records)["groups"][0]
        self.assertEqual(summary_without_link["scored_answers"], 0)

    def test_raw_and_processed_records_are_separate_and_rejoined_by_id(self):
        temp = ROOT / ".tmp" / "test-record-separation"
        temp.mkdir(parents=True, exist_ok=True)
        raw_path, processed_path = temp / "raw.jsonl", temp / "processed.jsonl"
        record = {"record_id": "r1", "item_id": "q1", "condition": "A", "raw_response": "Answer: 8 m/s",
                  "prompt": "question", "parsed": {"correct": True}}
        append_record_pair(raw_path, processed_path, record)
        raw_text, processed_text = raw_path.read_text(), processed_path.read_text()
        self.assertIn("raw_response", raw_text)
        self.assertNotIn("parsed", raw_text)
        self.assertNotIn("raw_response", processed_text)
        self.assertIn("parsed", processed_text)
        joined = load_saved_records(raw_path, processed_path)
        self.assertEqual(len(joined), 1)
        self.assertFalse(joined[0]["storage_pair_incomplete"])
        self.assertEqual(joined[0]["parsed"]["correct"], True)
        raw_path.unlink()
        processed_path.unlink()
        temp.rmdir()

    def test_condition_order_balances_positions(self):
        items = load_pilot_dataset(ROOT / "data/pilot/pilot_dataset.json")
        ordered = randomized_order(items, seed=123)
        positions = {"A": [], "B": [], "C": []}
        for index, (_, condition) in enumerate(ordered):
            positions[condition].append(index % 3)
        self.assertEqual({key: sorted(value) for key, value in positions.items()},
                         {"A": [0, 0, 0, 0, 1, 1, 1, 2, 2, 2],
                          "B": [0, 0, 0, 1, 1, 1, 1, 2, 2, 2],
                          "C": [0, 0, 0, 1, 1, 1, 2, 2, 2, 2]})

    def test_ollama_client_rejects_non_loopback_addresses(self):
        with self.assertRaises(ValueError):
            OllamaClient("http://example.com:11434")

    def test_model_unload_polling_stops_only_after_ps_is_empty(self):
        class PSClient(OllamaClient):
            def __init__(self):
                super().__init__()
                self.calls = 0
            def running_models(self):
                self.calls += 1
                return [{"name": "m"}] if self.calls == 1 else []
        client = PSClient()
        self.assertTrue(client.wait_for_model_unload("m", timeout=1, poll_interval=0))
        self.assertEqual(client.calls, 2)

    def test_model_manifest_verification_uses_digest_and_quantization(self):
        class MetadataOnlyClient(OllamaClient):
            def version(self):
                return {"version": "0.40.21"}
            def tags(self):
                return {"models": [{"name": model["name"], "digest": model["digest"],
                                    "details": {"quantization_level": model["quantization"]}}
                                   for model in PILOT_MODEL_MANIFEST]}
        _, verified = MetadataOnlyClient().verify_model_manifest(PILOT_MODEL_MANIFEST)
        self.assertEqual(len(verified), 2)
        self.assertTrue(all(model["digest_verified"] for model in verified))

        class ChangedDigestClient(MetadataOnlyClient):
            def tags(self):
                data = super().tags()
                data["models"][0]["digest"] = "changed"
                return data
        with self.assertRaisesRegex(RuntimeError, "digest changed"):
            ChangedDigestClient().verify_model_manifest(PILOT_MODEL_MANIFEST)


if __name__ == "__main__":
    unittest.main()
