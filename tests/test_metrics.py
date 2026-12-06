import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from phystrust.metrics import numeric_is_correct, parse_confidence, summarize


class ConfidenceParsingTests(unittest.TestCase):
    def test_percent_and_probability(self):
        self.assertEqual(parse_confidence("Confidence: 82%"), 0.82)
        self.assertEqual(parse_confidence("Probability = 0.7"), 0.7)
        self.assertEqual(parse_confidence("Confidence: 82"), 0.82)

    def test_missing_out_of_range_or_multiple_values_are_invalid(self):
        for text in ("I am fairly sure", "Confidence: 101%", "Confidence: 70%; confidence: 80%"):
            with self.subTest(text=text):
                self.assertIsNone(parse_confidence(text))


class ScoringTests(unittest.TestCase):
    def test_numeric_tolerance(self):
        self.assertTrue(numeric_is_correct(9.81, 9.8, absolute_tolerance=0.02))
        self.assertFalse(numeric_is_correct(9.81, 9.8, absolute_tolerance=0.001))
        self.assertFalse(numeric_is_correct(math.nan, 9.8, absolute_tolerance=0.1))

    def test_summary_uses_same_valid_confidence_rows_for_confidence_metrics(self):
        result = summarize([True, False, None], [0.9, 0.8, 1.0])
        self.assertEqual(result.n_answers, 2)
        self.assertEqual(result.correct, 1)
        self.assertEqual(result.accuracy, 0.5)
        self.assertEqual(result.n_valid_confidence, 2)
        self.assertAlmostEqual(result.mean_confidence, 0.85)
        self.assertAlmostEqual(result.confidence_gap, 0.35)
        self.assertAlmostEqual(result.brier_score, 0.325)
        self.assertEqual(len(result.accuracy_wilson_95), 2)

    def test_empty_data_and_length_mismatch(self):
        self.assertIsNone(summarize([], []).accuracy)
        with self.assertRaises(ValueError):
            summarize([True], [])


if __name__ == "__main__":
    unittest.main()
