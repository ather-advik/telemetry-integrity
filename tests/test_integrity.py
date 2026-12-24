import unittest
from telemetry_integrity import analyze_rows, parse_timestamp


class TelemetryIntegrityTests(unittest.TestCase):
    def test_clean_sequence_with_timezone_normalization(self):
        result = analyze_rows([
            {"timestamp": "2026-01-01T00:00:00Z"},
            {"timestamp": "2025-12-31T19:00:02-05:00"},
        ], max_gap_seconds=3)
        self.assertEqual((result.rows, result.valid_timestamps), (2, 2))
        self.assertEqual(result.findings, ())

    def test_reports_duplicate_order_and_gap(self):
        result = analyze_rows([
            {"timestamp": "2026-01-01T00:00:00Z"},
            {"timestamp": "2026-01-01T00:00:05Z"},
            {"timestamp": "2026-01-01T00:00:00Z"},
        ], max_gap_seconds=3)
        self.assertEqual(result.duplicate_timestamps, 1)
        self.assertEqual(result.out_of_order_pairs, 1)
        self.assertEqual(result.gaps_over_limit, 1)
        self.assertEqual({f.kind for f in result.findings}, {"large_gap", "duplicate_timestamp", "out_of_order"})

    def test_invalid_and_missing_timestamps_are_counted(self):
        result = analyze_rows([{"timestamp": "not a date"}, {"timestamp": ""}, {}])
        self.assertEqual(result.invalid_timestamps, 3)
        self.assertEqual([f.kind for f in result.findings], ["invalid_timestamp", "missing_timestamp", "missing_timestamp"])

    def test_rejects_nonpositive_gap_limit(self):
        with self.assertRaises(ValueError):
            analyze_rows([], max_gap_seconds=0)

    def test_naive_timestamp_is_utc(self):
        self.assertEqual(parse_timestamp("2026-01-01T00:00:00" ).isoformat(), "2026-01-01T00:00:00+00:00")


if __name__ == "__main__":
    unittest.main()
